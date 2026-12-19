# OlivOSPluginArchive

> OlivOS 论坛「插件市场」版块的延伸归档仓库

本仓库由 [OlivOS 插件市场](https://plugin.olivos.run/) 维护者维护，是 [OlivOS 论坛](https://forum.olivos.run/)「插件市场」版块的延伸与归档。

由于 OlivOS 论坛与 OlivOS 插件市场均由 OlivOS-Team 运营，论坛插件市场中发布的插件会由维护者**先行原样归档**到这里，用于让插件进入新版插件市场并在无需登录论坛的情况下提供 OPK 下载。**你的插件版权与原始许可证始终归你（原作者）所有**；这里也作为原作者后续**认领、补充信息、更新或下架**插件的入口。

如果你在这里看到了自己的插件：

- 欢迎通过 [作者认领 / 确认归档](.github/ISSUE_TEMPLATE/claim.yml) 认领你的插件，补充你的 GitHub 账号、许可证或最新版本信息；
- 你随时可以要求更新、更正信息、下架归档，或迁移到你自己的 GitHub 仓库；
- 即使你不想让插件继续被归档，也可以直接提交 [下架 / 迁移申请](.github/ISSUE_TEMPLATE/takedown-request.yml)，我们会尽快处理，无需说明理由。

## 归档说明

- 你的插件会出现在新版插件市场中，展示原论坛帖中的署名、简介以及原论坛帖链接；
- 插件 OPK 原文件会以 GitHub Release 资产的形式公开托管，用户无需登录论坛即可下载；
- 如果你在论坛上传的是 ZIP 包（内含 OPK 与说明等），我们只会取出其中的 `.opk` 原文件并上传为 `<namespace>.opk`；外层 ZIP 不会上传到 Release，仅在 `provenance.json` 的 `original_filename` 中记录原附件名，`opk_sha256` / `opk_size` 对应取出的 OPK 文件；
- 对于含非 ASCII 字符的 namespace，GitHub 会自动清理 Release 资产的实际文件名（例如 `OlivaDraw.opk` 或 `default.opk`），但 OPK 文件内容、归档元数据中的 `<namespace>.opk` 以及市场引用不受影响；
- 归档不会改变你的原始许可证，也不会修改或重新打包你的 OPK 文件；
- 你认领后，我们可以在 `provenance.json` 中记录你的认领状态、GitHub 账号等信息；
- 如果你之后建立了自己的 GitHub 仓库，我们可以把市场条目迁移到你的仓库。

## 仓库结构

```text
plugins/
└── <namespace>/
    ├── olivos-plugin.json   # 你的插件在市场中的展示信息
    ├── provenance.json      # 归档来源、认领状态与 OPK 校验信息
    └── README.md            # 可选：原帖说明或使用说明
templates/                   # 新增归档时可参考的模板
scripts/
├── validate_archive.py      # 校验归档元数据
└── verify_release.py        # 校验 Release 中的 OPK 文件
```

- 本仓库不保存 `.opk` 或压缩包；OPK 原文件只作为 GitHub Release 资产发布。
- 你的插件目录中只会放置上述元数据以及原插件自带的 `LICENSE` / `NOTICE` 文件。
- **本仓库只维护归档侧的 `olivos-plugin.json`（manifest）与归档元数据；插件市场的登记条目 `plugins/<namespace>/entry.json` 属于 [OlivOSPluginHub](https://github.com/OlivOS-Team/OlivOSPluginHub)，由市场维护者在 PluginHub 仓库中创建和更新，不会放到本仓库。**

## 你的插件会被怎样展示

每个归档插件对应一个目录，目录名就是你的插件 `namespace`：

- `olivos-plugin.json`：记录插件简介、分类、作者署名、原论坛帖地址、许可证与 OPK 文件名等信息；其中 `license` 与你的原始许可证一致，未知时写 `NOASSERTION`，不会擅自替你把插件改成开源协议；
- `provenance.json`：记录原论坛帖 ID 与链接、你的署名、原始附件名、版本号与 SVN、归档依据（`archive_basis`）、认领状态（`claim_status`）以及原始 OPK 的 SHA-256 和文件大小；
- GitHub Release：每个版本对应一个 `<namespace>-v<version>` 的 Release，附件命名为 `<namespace>.opk`，内容与你发布的 OPK 原文件保持一致（非 ASCII namespace 的实际文件名以 GitHub 清理后的名称为准）；
- 市场引用：新版插件市场通过 `pinned` 模式引用本仓库的 manifest 与 Release 下载地址，并展示原论坛帖链接。

## 你可以做什么

### 认领我的插件

欢迎提交 [作者认领 / 确认归档](.github/ISSUE_TEMPLATE/claim.yml)，告诉我们你的 `namespace`、原论坛帖链接以及希望补充或更正的信息。认领后我们会将 `provenance.json` 中的 `claim_status` 更新为 `claimed`，并记录 `claimed_by` 与 `claimed_at`。

### 我希望主动申请归档我的插件

提交 [插件归档申请](.github/ISSUE_TEMPLATE/archive-request.yml) 即可；也可以阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 自行提交 PR。

### 更新、下架或迁移到自己的 GitHub

- **更新版本 / 更正信息**：通过 [更新信息 / 版本申请](.github/ISSUE_TEMPLATE/update-info.yml) 告诉我们新版本或需要更正的内容；
- **下架归档**：原作者可随时要求下架，无需说明理由；我们会删除或停用对应 Release，并将市场条目下架；
- **迁移到自己的 GitHub**：如果你建立了自己的 GitHub 仓库，我们可以将市场引用改为你的仓库，并移除或保留本仓库中的归档。

## 如果你希望自行提交 PR

你也可以直接按模板提交 PR：

```bash
python scripts/validate_archive.py --all --market-root ../OlivOSPluginHub
```

PR 合并后，Release 与市场条目由维护者创建和登记，你无需操作 GitHub Release 或市场仓库。

## 许可证与版权

- **你的插件**：版权与许可证完全归你所有；本仓库不会对你的 OPK 或源码主张任何额外权利。详见 [LICENSING.md](LICENSING.md)。
- **本仓库自身的脚本、工作流、模板与文档**：采用 GNU Affero General Public License v3.0（AGPL-3.0，见根目录 [LICENSE](LICENSE)）；该许可证不适用于任何归档插件 OPK。
