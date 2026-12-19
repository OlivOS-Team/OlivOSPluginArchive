#!/usr/bin/env python3
"""校验 OlivOSPluginArchive 的插件归档元数据（manifest 与 provenance）。

用法示例：
    python scripts/validate_archive.py --all --market-root ../OlivOSPluginHub
    python scripts/validate_archive.py plugins/ExamplePlugin
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
NAMESPACE_RE = re.compile(r"^[^\W\d]\w*$")
NAMESPACE_STRICT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
LICENSE_RE = re.compile(r"^[A-Za-z0-9.+\-]+$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FORUM_URL_RE = re.compile(r"^https://forum\.olivos\.run/d/(\d+)(?:-[^/?#]+)?/?$")
MAX_OPK_BYTES = 100 * 1024 * 1024
MAX_OPK_SIZE = MAX_OPK_BYTES

ALLOWED_TOP_FILES = {
    "olivos-plugin.json",
    "provenance.json",
    "README.md",
    "LICENSE",
    "LICENSE.md",
    "LICENSE.txt",
    "NOTICE",
    "NOTICE.md",
}

PROVENANCE_REQUIRED = {
    "schema_version",
    "namespace",
    "version",
    "svn",
    "forum_topic_id",
    "forum_url",
    "original_author",
    "original_filename",
    "archived_at",
    "archived_by",
    "archive_basis",
    "claim_status",
    "original_license",
    "opk_sha256",
    "opk_size",
}
PROVENANCE_ALLOWED = PROVENANCE_REQUIRED | {
    "compat_mode",
    "authorization",
    "authorization_evidence",
    "claimed_by",
    "claimed_at",
    "notes",
}
ARCHIVE_BASES = {"forum_mirror", "author_authorized", "author_claimed"}
CLAIM_STATUSES = {"unclaimed", "claimed"}


def _reject_constant(value: str) -> Any:
    raise ValueError(f"不允许非标准 JSON 常量: {value}")


def load_json(path: Path) -> Any:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"{path}: 不允许 UTF-8 BOM")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{path}: 不是合法 UTF-8 编码: {exc}") from exc
    try:
        return json.loads(text, parse_constant=_reject_constant)
    except ValueError as exc:
        raise ValueError(f"{path}: JSON 解析失败: {exc}") from exc


def _market_validate_file(market_root: Path, instance_path: Path, schema_name: str) -> list[str]:
    scripts_dir = market_root / "scripts"
    schema_path = market_root / "schemas" / schema_name
    if not (scripts_dir / "schema_validation.py").is_file():
        return [f"市场仓库缺少校验器: {scripts_dir / 'schema_validation.py'}"]
    if not schema_path.is_file():
        return [f"市场仓库缺少 Schema: {schema_path}"]
    scripts_str = str(scripts_dir)
    if scripts_str not in sys.path:
        sys.path.insert(0, scripts_str)
    try:
        from schema_validation import validate_file  # type: ignore
    except Exception as exc:  # pragma: no cover - 环境异常
        return [f"无法加载市场校验器: {exc}"]
    return validate_file(instance_path, schema_path)


def _basic_manifest_errors(manifest: dict[str, Any], ns: str) -> list[str]:
    errors: list[str] = []
    required = ("schema_version", "namespace", "summary", "category", "license", "repository", "release")
    for field in required:
        if field not in manifest:
            errors.append(f"manifest 缺少必填字段 '{field}'")
    if manifest.get("schema_version") != 1:
        errors.append("manifest schema_version 必须为 1")
    if manifest.get("namespace") != ns:
        errors.append(
            f"manifest namespace ({manifest.get('namespace')!r}) 与目录名 ({ns!r}) 不一致"
        )
    if not isinstance(manifest.get("repository"), str) or not str(manifest.get("repository")).startswith("https://"):
        errors.append("manifest repository 必须是 https:// URL")
    release = manifest.get("release")
    if not isinstance(release, dict):
        errors.append("manifest release 必须为对象")
    elif release.get("asset_name") != f"{ns}.opk":
        errors.append(
            f"manifest release.asset_name 必须为 {ns}.opk，实际为 {release.get('asset_name')!r}"
        )
    license_value = manifest.get("license")
    if not isinstance(license_value, str) or not LICENSE_RE.match(license_value):
        errors.append("manifest license 必须匹配 ^[A-Za-z0-9.+\\-]+$")
    return errors


def _validate_provenance(data: dict[str, Any], ns: str, manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["provenance 顶层必须为对象"]

    missing = sorted(PROVENANCE_REQUIRED - set(data))
    if missing:
        errors.append(f"provenance 缺少必填字段: {', '.join(missing)}")
    extra = sorted(set(data) - PROVENANCE_ALLOWED)
    if extra:
        errors.append(f"provenance 包含不允许的字段: {', '.join(extra)}")

    if data.get("schema_version") != 1:
        errors.append("provenance schema_version 必须为 1")
    if data.get("namespace") != ns:
        errors.append(
            f"provenance namespace ({data.get('namespace')!r}) 与目录名 ({ns!r}) 不一致"
        )

    version = data.get("version")
    if not isinstance(version, str) or not version or len(version) > 64:
        errors.append("provenance version 必须是非空字符串（≤64 字符）")
    svn = data.get("svn")
    if not isinstance(svn, int) or isinstance(svn, bool) or svn < 0:
        errors.append("provenance svn 必须是非负整数")

    topic_id = data.get("forum_topic_id")
    if not isinstance(topic_id, int) or isinstance(topic_id, bool) or topic_id < 1:
        errors.append("provenance forum_topic_id 必须是正整数")
    forum_url = data.get("forum_url")
    if not isinstance(forum_url, str):
        errors.append("provenance forum_url 必须是字符串")
    else:
        match = FORUM_URL_RE.match(forum_url)
        if not match:
            errors.append(
                "provenance forum_url 必须形如 https://forum.olivos.run/d/<topic_id>"
            )
        elif isinstance(topic_id, int) and not isinstance(topic_id, bool) and int(match.group(1)) != topic_id:
            errors.append(
                f"provenance forum_url 的主题 ID ({match.group(1)}) 与 forum_topic_id ({topic_id}) 不一致"
            )

    for field, max_len in (
        ("original_author", 120),
        ("original_filename", 256),
        ("archived_by", 120),
    ):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"provenance {field} 必须是非空字符串")
        elif len(value) > max_len:
            errors.append(f"provenance {field} 长度不能超过 {max_len}")

    archive_basis = data.get("archive_basis")
    if archive_basis not in ARCHIVE_BASES:
        errors.append(
            f"provenance archive_basis 必须是 {sorted(ARCHIVE_BASES)} 之一"
        )
    compat_mode = data.get("compat_mode")
    if compat_mode is not None and not isinstance(compat_mode, bool):
        errors.append("provenance compat_mode 必须是布尔值")
    claim_status = data.get("claim_status")
    if claim_status not in CLAIM_STATUSES:
        errors.append(
            f"provenance claim_status 必须是 {sorted(CLAIM_STATUSES)} 之一"
        )
    claimed_by = data.get("claimed_by")
    if claimed_by is not None:
        if not isinstance(claimed_by, str) or not claimed_by.strip() or len(claimed_by) > 120:
            errors.append("provenance claimed_by 必须是非空字符串（≤120 字符）")
    claimed_at = data.get("claimed_at")
    if claimed_at is not None:
        if not isinstance(claimed_at, str) or not DATE_RE.match(claimed_at):
            errors.append("provenance claimed_at 必须是 YYYY-MM-DD 日期")
        else:
            try:
                date.fromisoformat(claimed_at)
            except ValueError:
                errors.append(f"provenance claimed_at 不是合法日期: {claimed_at}")
    if claim_status == "claimed":
        if not isinstance(claimed_by, str) or not claimed_by.strip():
            errors.append("provenance claim_status 为 claimed 时必须填写 claimed_by")
        if not isinstance(claimed_at, str) or not DATE_RE.match(claimed_at):
            errors.append("provenance claim_status 为 claimed 时必须填写 claimed_at（YYYY-MM-DD）")

    archived_at = data.get("archived_at")
    if not isinstance(archived_at, str) or not DATE_RE.match(archived_at):
        errors.append("provenance archived_at 必须是 YYYY-MM-DD 日期")
    else:
        try:
            date.fromisoformat(archived_at)
        except ValueError:
            errors.append(f"provenance archived_at 不是合法日期: {archived_at}")

    original_license = data.get("original_license")
    if not isinstance(original_license, str) or not LICENSE_RE.match(original_license):
        errors.append("provenance original_license 必须匹配 ^[A-Za-z0-9.+\\-]+$")
    elif isinstance(manifest, dict) and manifest.get("license") != original_license:
        errors.append(
            "provenance original_license 必须与 manifest license 一致"
        )

    sha = data.get("opk_sha256")
    if not isinstance(sha, str) or not SHA256_RE.match(sha):
        errors.append("provenance opk_sha256 必须是 64 位小写十六进制 SHA-256")
    size = data.get("opk_size")
    if not isinstance(size, int) or isinstance(size, bool) or size < 1:
        errors.append("provenance opk_size 必须是正整数")
    elif size > MAX_OPK_SIZE:
        errors.append(f"provenance opk_size 超过上限 {MAX_OPK_SIZE} 字节")

    authorization = data.get("authorization")
    if authorization is not None:
        if not isinstance(authorization, str) or not authorization.strip() or len(authorization) > 500:
            errors.append("provenance authorization 必须是非空字符串（≤500 字符）")
    evidence = data.get("authorization_evidence")
    if evidence is not None:
        if not isinstance(evidence, str) or not evidence.strip() or len(evidence) > 512:
            errors.append("provenance authorization_evidence 必须是非空字符串（≤512 字符）")
    notes = data.get("notes")
    if notes is not None:
        if not isinstance(notes, str) or len(notes) > 2000:
            errors.append("provenance notes 必须是不超过 2000 字符的字符串")

    if isinstance(manifest, dict):
        manifest_forum = manifest.get("forum_url")
        if not isinstance(manifest_forum, str) or not manifest_forum:
            errors.append("manifest forum_url 必填，用于标记原论坛帖来源")
        elif isinstance(forum_url, str) and manifest_forum != forum_url:
            errors.append("manifest forum_url 必须与 provenance forum_url 一致")
    return errors


def validate_plugin(plugin_dir: Path, market_root: Path | None = None) -> list[str]:
    errors: list[str] = []
    ns = plugin_dir.name

    if not plugin_dir.is_dir():
        return [f"插件目录不存在: {plugin_dir}"]

    for child in sorted(plugin_dir.iterdir()):
        if child.is_dir():
            errors.append(f"归档元数据目录不允许包含子目录: {child.name}")
        elif child.name not in ALLOWED_TOP_FILES:
            errors.append(
                f"归档元数据目录包含不允许的文件: {child.name}（OPK/源码请通过 GitHub Releases 发布）"
            )

    manifest_path = plugin_dir / "olivos-plugin.json"
    provenance_path = plugin_dir / "provenance.json"
    manifest: dict[str, Any] | None = None
    provenance: dict[str, Any] | None = None

    if not manifest_path.is_file():
        errors.append("缺少 olivos-plugin.json")
    else:
        try:
            loaded = load_json(manifest_path)
            if not isinstance(loaded, dict):
                errors.append("olivos-plugin.json 顶层必须为对象")
            else:
                manifest = loaded
        except ValueError as exc:
            errors.append(str(exc))

    if not provenance_path.is_file():
        errors.append("缺少 provenance.json")
    else:
        try:
            loaded = load_json(provenance_path)
            if not isinstance(loaded, dict):
                errors.append("provenance.json 顶层必须为对象")
            else:
                provenance = loaded
        except ValueError as exc:
            errors.append(str(exc))

    compat_mode = isinstance(provenance, dict) and provenance.get("compat_mode") is True
    ns_pattern = NAMESPACE_RE if compat_mode else NAMESPACE_STRICT_RE
    if not ns_pattern.match(ns) or len(ns) > 128:
        errors.append(
            f"目录名不是合法 namespace（非 ASCII 需在 provenance 设置 compat_mode: true）: {ns!r}"
        )

    if manifest is not None:
        if market_root is not None:
            market_errors = _market_validate_file(market_root, manifest_path, "plugin-manifest.schema.json")
            errors.extend(f"manifest schema: {err}" for err in market_errors)
        else:
            errors.extend(_basic_manifest_errors(manifest, ns))
            if NAMESPACE_RE.match(ns) and manifest.get("namespace") != ns:
                errors.append(
                    f"manifest namespace ({manifest.get('namespace')!r}) 与目录名 ({ns!r}) 不一致"
                )
        release = manifest.get("release")
        if isinstance(release, dict) and release.get("asset_name") != f"{ns}.opk":
            if f"manifest release.asset_name 必须为 {ns}.opk，实际为 {release.get('asset_name')!r}" not in errors:
                errors.append(
                    f"manifest release.asset_name 必须为 {ns}.opk，实际为 {release.get('asset_name')!r}"
                )

    if provenance is not None:
        errors.extend(_validate_provenance(provenance, ns, manifest or {}))

    return errors


def _discover_plugin_dirs(root: Path) -> list[Path]:
    plugins_dir = root / "plugins"
    if not plugins_dir.is_dir():
        return []
    return sorted(path for path in plugins_dir.iterdir() if path.is_dir())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="校验 OlivOSPluginArchive 元数据")
    parser.add_argument("paths", nargs="*", help="要校验的插件目录或文件（默认校验 plugins/ 下全部）")
    parser.add_argument("--root", default=str(ROOT), help="归档仓库根目录")
    parser.add_argument(
        "--market-root",
        default=None,
        help="OlivOSPluginHub 仓库路径（用于复用插件 manifest Schema 校验）",
    )
    parser.add_argument("--all", action="store_true", help="校验全部插件目录")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    market_root = Path(args.market_root).resolve() if args.market_root else None
    if market_root is not None and not market_root.is_dir():
        print(f"ERROR: market-root 不存在: {market_root}", file=sys.stderr)
        return 2

    if args.paths:
        targets: list[Path] = []
        for raw in args.paths:
            path = Path(raw)
            if not path.is_absolute():
                path = (Path.cwd() / path).resolve()
            if path.is_file():
                path = path.parent
            targets.append(path)
    else:
        targets = _discover_plugin_dirs(root)

    errors: list[str] = []
    for path in root.rglob("*"):
        if ".git" in path.parts or not path.is_file():
            continue
        if path.suffix.lower() in {".opk", ".zip"}:
            errors.append(f"{path.relative_to(root)}: 归档仓库不允许存放 .opk/.zip 文件（请使用 GitHub Releases）")

    if not targets:
        print("未发现插件目录。")
    else:
        for plugin_dir in targets:
            plugin_errors = validate_plugin(plugin_dir, market_root)
            if plugin_errors:
                for err in plugin_errors:
                    print(f"ERROR {plugin_dir.name or plugin_dir}: {err}")
                errors.extend(f"{plugin_dir}: {err}" for err in plugin_errors)
            else:
                print(f"OK {plugin_dir.name}")

    if errors:
        print(f"\n校验失败：{len(errors)} 个问题")
        return 1
    print(f"\n校验通过：{len(targets)} 个插件目录")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
