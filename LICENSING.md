# 许可证与版权说明

本仓库是 OlivOS 论坛「插件市场」版块的延伸归档仓库。如果你在这里看到了自己的插件，或者正在考虑让我们归档你的插件，这份说明写给你（原作者）：你的插件如何授权、你的权利有哪些，以及本仓库自身的许可证范围。

## 你的插件（OPK 与源码）

- **版权始终归你所有**：你的插件进入归档仓库后，版权不会转移给 OlivOS-Team 或本仓库；
- **你的许可证保持不变**：归档不会修改你的原始许可证。归档条目中的 `license` 与 `original_license` 会记录你声明的许可证；如果你没有指定许可证，我们会填写 `NOASSERTION`，不会擅自替你把插件改成任何开源协议；
- **原样分发**：你的 OPK 原文件会原样发布到 GitHub Release，我们不会修改或重新打包你的插件；
- **保留你的声明**：如果你的插件自带 `LICENSE` 或 `NOTICE`，会原样保存在 `plugins/<namespace>/` 中；
- **归档依据**：由于论坛与插件市场均由 OlivOS-Team 运营，你在论坛「插件市场」版块发布的插件会先行原样归档到这里，仅用于本仓库与 OlivOS 插件市场展示、分发你在论坛发布的 OPK 版本；这不改变你原有的任何权利；
- **你可以随时认领、更新、下架或迁移**：通过 [作者认领](.github/ISSUE_TEMPLATE/claim.yml) 补充信息，通过 [更新信息 / 版本申请](.github/ISSUE_TEMPLATE/update-info.yml) 发布新版本或更正内容；如果你不希望插件继续被归档，可直接提交 [下架 / 迁移申请](.github/ISSUE_TEMPLATE/takedown-request.yml)，我们会删除或停用对应 Release 并同步下架市场条目。

## 本仓库自身的许可证

- 本仓库的脚本、工作流、Issue 模板与说明文档采用 **GNU Affero General Public License v3.0（AGPL-3.0）**，全文见根目录 [LICENSE](LICENSE)，与 OlivOS、OlivOSPluginHub 的许可证保持一致；
- **该许可证只约束本仓库自身的基础设施，与你的插件无关**：它不会将 AGPL-3.0 或任何其他许可证强加给你的插件；
- 归档目录中的 `olivos-plugin.json`、`provenance.json` 用于市场展示与归档校验记录，不是对你插件源码的重新授权。
