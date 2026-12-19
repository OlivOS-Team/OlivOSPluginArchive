#!/usr/bin/env python3
"""校验 GitHub Release 资产与归档元数据、OPK 安全扫描结果是否一致。

通常在 Release 发布后由 GitHub Actions 调用：
    python scripts/verify_release.py --tag ExamplePlugin-v1.0.0 --asset-dir release-assets --market-root ../OlivOSPluginHub
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from validate_archive import (  # noqa: E402
    ROOT,
    load_json,
    validate_plugin,
)

TAG_RE = re.compile(r"^([^\W\d]\w*)-v(.+)$")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(131072), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _dependency_namespaces(manifest: dict[str, Any]) -> set[str]:
    names: set[str] = set()
    deps = manifest.get("dependencies") or {}
    if isinstance(deps, dict):
        for key in ("plugins", "optional_plugins"):
            for item in deps.get(key) or []:
                if isinstance(item, dict) and isinstance(item.get("namespace"), str):
                    names.add(item["namespace"])
    return names


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="校验归档 Release 资产")
    parser.add_argument("--tag", required=True, help="Release tag，格式 <namespace>-v<version>")
    parser.add_argument("--asset-dir", required=True, help="已下载的 Release 资产目录")
    parser.add_argument("--root", default=str(ROOT), help="归档仓库根目录")
    parser.add_argument(
        "--market-root",
        default=str(ROOT.parent / "OlivOSPluginHub"),
        help="OlivOSPluginHub 仓库路径（用于 OPK 扫描）",
    )
    args = parser.parse_args(argv)

    errors: list[str] = []
    match = TAG_RE.match(args.tag)
    if not match:
        print(f"ERROR: Release tag 不符合 <namespace>-v<version> 约定: {args.tag}", file=sys.stderr)
        return 1
    ns, tag_version = match.group(1), match.group(2)

    root = Path(args.root).resolve()
    market_root = Path(args.market_root).resolve()
    asset_dir = Path(args.asset_dir).resolve()
    plugin_dir = root / "plugins" / ns

    errors.extend(validate_plugin(plugin_dir, market_root if market_root.is_dir() else None))

    manifest: dict[str, Any] = {}
    provenance: dict[str, Any] = {}
    try:
        loaded_manifest = load_json(plugin_dir / "olivos-plugin.json")
        if isinstance(loaded_manifest, dict):
            manifest = loaded_manifest
    except Exception as exc:
        errors.append(f"无法读取 manifest: {exc}")
    try:
        loaded_provenance = load_json(plugin_dir / "provenance.json")
        if isinstance(loaded_provenance, dict):
            provenance = loaded_provenance
    except Exception as exc:
        errors.append(f"无法读取 provenance: {exc}")

    expected_name = f"{ns}.opk"
    asset_path = asset_dir / expected_name
    if not asset_dir.is_dir():
        errors.append(f"资产目录不存在: {asset_dir}")
    else:
        opk_files = sorted(p for p in asset_dir.iterdir() if p.is_file() and p.suffix.lower() == ".opk")
        if len(opk_files) != 1:
            errors.append(
                f"资产目录应只包含一个 {expected_name}，实际为: {[p.name for p in opk_files]}"
            )
        elif opk_files[0].name == expected_name:
            asset_path = opk_files[0]
        elif not ns.isascii():
            # GitHub Releases 会清理非 ASCII 资产文件名（例如 default.opk）；
            # Unicode namespace 按唯一 OPK 文件的内容哈希、app.json 与安全扫描结果校验。
            asset_path = opk_files[0]
        else:
            errors.append(
                f"资产目录应只包含一个 {expected_name}，实际为: {[p.name for p in opk_files]}"
            )

    if not asset_path.is_file():
        errors.append(f"缺少 Release 资产: {expected_name}")

    if provenance.get("version") != tag_version:
        errors.append(
            f"Release tag 版本 ({tag_version}) 与 provenance.version ({provenance.get('version')!r}) 不一致"
        )

    app: dict[str, Any] = {}
    if asset_path.is_file():
        actual_size = asset_path.stat().st_size
        actual_sha = sha256_file(asset_path)
        if provenance.get("opk_size") != actual_size:
            errors.append(
                f"资产大小与 provenance.opk_size 不一致: 实际 {actual_size}，声明 {provenance.get('opk_size')!r}"
            )
        if provenance.get("opk_sha256") != actual_sha:
            errors.append(
                f"资产 SHA-256 与 provenance.opk_sha256 不一致: 实际 {actual_sha}，声明 {provenance.get('opk_sha256')!r}"
            )

        if not market_root.is_dir():
            errors.append(f"market-root 不存在，无法执行 OPK 扫描: {market_root}")
        else:
            scripts_dir = market_root / "scripts"
            if str(scripts_dir) not in sys.path:
                sys.path.insert(0, str(scripts_dir))
            try:
                from opk_scan import inspect_opk  # type: ignore
            except Exception as exc:
                errors.append(f"无法加载市场 opk_scan: {exc}")
            else:
                report = inspect_opk(
                    asset_path,
                    filename=expected_name,
                    expected_namespace=ns,
                    require_exact_filename=True,
                    dependency_namespaces=_dependency_namespaces(manifest),
                    compat_mode=provenance.get("compat_mode") is True,
                )
                for err in report.get("errors") or []:
                    errors.append(f"OPK 扫描: {err}")
                for warn in report.get("warnings") or []:
                    print(f"WARN {ns}: OPK 扫描: {warn}")
                app = report.get("app") or {}
                if report.get("binary_files"):
                    print(f"WARN {ns}: 含二进制文件: {report['binary_files']}")
                print(f"OPK 扫描报告：{report.get('size')} 字节，sha256={report.get('sha256')}，namespace={report.get('namespace')}")

    if app:
        if app.get("version") != tag_version:
            errors.append(
                f"Release tag 版本 ({tag_version}) 与 app.json version ({app.get('version')!r}) 不一致"
            )
        if app.get("namespace") != ns:
            errors.append(
                f"app.json namespace ({app.get('namespace')!r}) 与 tag namespace ({ns!r}) 不一致"
            )
        if app.get("svn") != provenance.get("svn"):
            errors.append(
                f"app.json svn ({app.get('svn')!r}) 与 provenance.svn ({provenance.get('svn')!r}) 不一致"
            )

    if errors:
        print("\nRelease 校验失败：")
        for err in errors:
            print(f"- {err}")
        return 1
    print(f"\nRelease 校验通过：{ns} v{tag_version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
