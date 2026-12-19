# 作者指南

本仓库是 OlivOS 论坛「插件市场」版块的延伸归档仓库。论坛与插件市场均由 OlivOS-Team 运营，因此论坛中发布的插件会先由维护者原样归档到这里；你作为原作者可以随时认领、补充信息、更新版本、下架或将归档迁移到自己的 GitHub 仓库。

> 你的插件版权与原始许可证始终归你所有；归档不会修改你的 OPK 文件，也不会改变你的许可证。

## 1. 认领你的插件

如果你发现自己的插件已经被归档到这里：

1. 提交 [作者认领 / 确认归档](.github/ISSUE_TEMPLATE/claim.yml)，说明：
   - 插件 `namespace`、原论坛帖链接；
   - 你的身份（原作者或受委托提交）；
   - 可公开的 GitHub 账号（可选）；
   - 希望补充/更正的信息、许可证、最新版本等。
2. 维护者确认后会更新 `provenance.json`：
   - `claim_status` 改为 `claimed`；
   - 记录 `claimed_by` 与 `claimed_at`；
   - 可补充 `authorization` / `authorization_evidence`（例如公开认领回复链接）；
   - 按你的说明更新 `olivos-plugin.json` 中的署名、许可证、链接等信息。

认领不会自动把你的插件改为开源许可证；许可证仍由你决定，未知时保持 `NOASSERTION`。

## 2. 如果希望主动申请归档

如果你的插件尚未归档、希望进入新版插件市场，可以提交 [插件归档申请](.github/ISSUE_TEMPLATE/archive-request.yml)。

如果你熟悉 GitHub 流程，也可以直接提交 PR。每个插件一个目录，目录名必须等于插件 `namespace`：

```text
plugins/
└── <namespace>/
    ├── olivos-plugin.json   # 市场标准 manifest
    ├── provenance.json      # 归档来源、认领状态与 OPK 校验信息
    └── README.md            # 可选
```

操作步骤：

1. 复制 `templates/olivos-plugin.json` 与 `templates/provenance.json` 到 `plugins/<你的 namespace>/` 并填写真实信息；
2. 填写 `olivos-plugin.json` 时注意：
   - `namespace` 与目录名一致；
   - `summary` 为 10–120 字符、不能换行；
   - `license` 填写你的原始许可证；未知写 `NOASSERTION`；
   - `homepage` 与 `forum_url` 填原论坛帖地址；
   - `maintainers` 写明你的署名；如有 GitHub 账号可填写 `github`；
   - `release.asset_name` 固定为 `<namespace>.opk`；对于含非 ASCII 字符的 namespace，GitHub 会自动清理 Release 资产的实际文件名，但归档元数据仍记录为 `<namespace>.opk`，校验按内容哈希进行；
   - 如填写 `icon` / `screenshots`，请使用绝对 HTTPS URL。
3. 填写 `provenance.json` 时注意：
   - 如果你在论坛上传的附件本身是 `.opk`，直接使用原文件；如果附件是 ZIP 包，请解出其中唯一的 `.opk`（OPK 根目录应有 `app.json`），**不要修改 OPK 字节**；Release 只上传该 `.opk` 为 `<namespace>.opk`，外层 ZIP 不上传；`original_filename` 记录论坛原始附件名（`.zip` 或 `.opk`），`opk_sha256` / `opk_size` 对应取出的 OPK 文件；
   - `version`、`svn` 必须与 OPK 内 `app.json` 一致；若 `app.json` 未提供这两个字段，按 OlivOS 运行时默认值填写 `version: "0"`、`svn: 0`；`svn` 写成小数（如 `1.1`）或数字字符串（如 `"0.0.1"`）时按整数部分取整；`compatible_svn` 缺失时按默认值 `0` 记录；`author` 缺失时按默认值 `N/A` 处理，不影响加载，市场展示回退到 manifest 的 `maintainers`（论坛账号）；
   - `forum_topic_id` 是原论坛帖数字 ID，且与 `forum_url` 一致；
   - `original_author` 填你的论坛账号（username）；没有论坛账号时填显示名；
   - `original_license` 与 `olivos-plugin.json` 的 `license` 一致；
   - `archive_basis` 填 `forum_mirror`（论坛延伸归档，默认）或 `author_authorized` / `author_claimed`（作者主动授权/认领）；
   - `claim_status` 填 `unclaimed` 或 `claimed`；填 `claimed` 时必须同时填写 `claimed_by` 与 `claimed_at`；
   - `compat_mode`（可选布尔值，默认 `false`）：仅当旧插件依赖兼容策略（缺失 `version`/`svn`/`author`/`compatible_svn`、`svn` 小数/数字字符串、Unicode `namespace`、含 `__MACOSX/` 等 macOS 元数据、ZIP 成员名使用 Windows 反斜杠路径分隔符）时填写 `true`；正常新插件保持 `false` 或省略；
   - `opk_sha256`、`opk_size` 必须与实际 OPK 文件一致（可用 `sha256sum` 或 PowerShell `Get-FileHash` 计算）；
   - 各字段详细说明见 [templates/README.md](templates/README.md)。
4. **不要**把 OPK、压缩包或源码提交到本仓库；OPK 只通过 GitHub Release 发布；
5. 本地校验（需要同级目录存在 `OlivOSPluginHub` 仓库）：

   ```bash
   python scripts/validate_archive.py --all --market-root ../OlivOSPluginHub
   ```

6. 提交 PR。合并后，维护者会：
   - 创建或更新 Release（tag：`<namespace>-v<version>`，资产：`<namespace>.opk`）；
   - 校验 Release 资产哈希与 OPK 安全扫描结果；
   - 在 **OlivOSPluginHub** 仓库添加或更新对应的市场登记条目 `plugins/<namespace>/entry.json`（`pinned` 模式）并发布上线。该 `entry.json` 属于市场仓库，不放入本归档仓库。

## 3. 更新版本或更正信息

请提交 [更新信息 / 版本申请](.github/ISSUE_TEMPLATE/update-info.yml)，或直接提交 PR：

- **更新版本**：告知维护者新版本，并在 `provenance.json` 中更新 `version`、`svn`、`opk_sha256`、`opk_size`；维护者会创建新的 Release 并更新市场条目；
- **更新说明/分类/标签/署名/许可证**：修改对应 `olivos-plugin.json` 并提交 PR 或 Issue 即可；
- 同一个 Release 的资产不会被覆盖；每个新版本使用新的 tag。

## 4. 下架或迁移

- **下架**：原作者可随时通过 [下架 / 迁移申请](.github/ISSUE_TEMPLATE/takedown-request.yml) 要求下架，无需说明理由。我们会删除或停用对应 Release，并将市场中的插件置为下架/隐藏状态；
- **迁移到你的 GitHub 仓库**：如果你建立了自己的 GitHub 仓库，我们可以协助在市场条目中改为引用你的仓库，并移除或保留本仓库归档。

## 5. 版权与授权

- 你的插件版权与许可证始终归你所有；归档不会改变你的原始许可证，也不会修改你的 OPK 文件；
- 归档仅用于本仓库与 OlivOS 插件市场展示、分发你在论坛发布的 OPK 版本；
- 如果你不希望插件继续被归档，请通过下架申请联系我们，我们会优先处理。

## 6. 提交与沟通建议

- PR 标题示例：`archive: 新增 <namespace> v<version>`、`archive: 更新 <namespace> v<version>`、`archive: 认领 <namespace>`、`archive: 下架 <namespace>`；
- 请勿在 Issue 或 PR 中公开 API Key、Cookie 等敏感信息；
- 如对归档条目内容有疑问，可直接在对应 Issue/PR 中说明。
