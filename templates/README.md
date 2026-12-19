# 模板说明

请将模板复制到 `plugins/<你的 namespace>/`，并把占位符替换为你自己的插件信息。你只需要填写这些元数据，不需要把 OPK 文件提交到仓库——OPK 会由维护者发布到 GitHub Release。

> 本归档仓库只保存 `olivos-plugin.json`（manifest）与 `provenance.json`；插件市场的登记条目 `entry.json` 发布在 OlivOSPluginHub 仓库，由维护者维护，不在本仓库中。

## olivos-plugin.json

采用 OlivOS 插件市场标准 manifest，请注意：

- `namespace`：你的插件命名空间，必须与目录名一致；
- `summary`：10–120 字符的简介，不能换行；
- `category`：`core` / `trpg` / `utility` / `entertainment` / `admin` / `adapter` / `protocol` / `webui` / `other`；
- `license`：你的原始许可证，需与 `provenance.json` 的 `original_license` 一致；未知写 `NOASSERTION`；
- `description`：详细的插件说明、使用方式等；
- `repository`：保持 `https://github.com/OlivOS-Team/OlivOSPluginArchive`；
- `homepage`、`forum_url`：你的原论坛帖地址（`forum_url` 必填，并与 `provenance.json` 一致）；
- `maintainers`：你的署名；如果愿意公开 GitHub 账号，可填写 `github`；
- `release.asset_name`：固定为 `<你的 namespace>.opk`；
- 图标/截图（可选）：请使用绝对 HTTPS URL。

## provenance.json

| 字段 | 必填 | 填写说明 |
| --- | --- | --- |
| `schema_version` | 是 | 固定为 `1` |
| `namespace` | 是 | 你的插件 namespace，与目录名、manifest 一致 |
| `version` | 是 | 本次归档的插件版本号（与 OPK 内 `app.json` 的 `version`、Release tag 一致） |
| `svn` | 是 | 本次版本的 SVN（与 `app.json` 的 `svn` 一致，非负整数） |
| `forum_topic_id` | 是 | 你的原论坛帖数字 ID |
| `forum_url` | 是 | 你的原论坛帖地址，例如 `https://forum.olivos.run/d/123`，与 manifest `forum_url` 一致 |
| `original_author` | 是 | 你的署名或作者 ID |
| `original_filename` | 是 | 你在论坛上传的原始附件文件名（如果原附件是 ZIP 包，填写 ZIP 文件名；Release 只上传从中取出的 `<namespace>.opk`，不上传外层 ZIP） |
| `archived_at` | 是 | 归档日期，格式 `YYYY-MM-DD` |
| `archived_by` | 是 | 归档维护者（如果你自行提交 PR，可填 `OlivOSPluginHubAdmin`） |
| `archive_basis` | 是 | 归档依据：`forum_mirror`（论坛延伸归档，默认）、`author_authorized`（作者主动授权）、`author_claimed`（作者认领） |
| `claim_status` | 是 | 认领状态：`unclaimed`（尚未认领，默认）或 `claimed`（作者已认领） |
| `original_license` | 是 | 你的原始许可证；未知写 `NOASSERTION` |
| `opk_sha256` | 是 | 用于 Release 的 OPK 原文件的 64 位小写 SHA-256（可用 `sha256sum <文件>` 或 PowerShell `Get-FileHash` 计算；如果原附件是 ZIP，计算从中取出的 `.opk` 文件） |
| `opk_size` | 是 | 用于 Release 的 OPK 原文件字节数（1–104857600；如果原附件是 ZIP，填写取出的 `.opk` 大小） |
| `claimed_by` | 否 | 认领者署名/账号；当 `claim_status` 为 `claimed` 时必填（≤120 字符） |
| `claimed_at` | 否 | 认领日期 `YYYY-MM-DD`；当 `claim_status` 为 `claimed` 时必填 |
| `authorization` | 否 | 授权说明（≤500 字符），可用于补充作者授权/认领说明 |
| `authorization_evidence` | 否 | 可公开的授权或认领回复链接（≤512 字符） |
| `notes` | 否 | 给你的补充说明（≤2000 字符），例如授权范围或版本备注 |

不允许填写未列出的字段，以避免拼写错误导致校验失败。
