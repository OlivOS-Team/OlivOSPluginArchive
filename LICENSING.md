# 许可证与版权说明

本仓库是 OlivOS 论坛「插件市场」版块的延伸归档仓库，采用**分层许可**：本仓库自身的基础设施与你（原作者）的插件相互独立，归档不会改变你的插件许可证。

## 1. 你的插件（OPK 与源码）

- 版权始终归你（原作者）所有；
- 你的插件按你的原始许可证分发，许可证记录在 `olivos-plugin.json` 的 `license` 与 `provenance.json` 的 `original_license`；
- 若你未指定许可证，统一填写 `NOASSERTION`，我们不擅自替你把插件改成任何开源协议；
- 你的 OPK 文件保持原样发布到 GitHub Release，我们不修改、不重新打包、不重新许可；
- 如果原插件自带 `LICENSE` / `NOTICE`，原样保存在 `plugins/<namespace>/` 中；
- 由于论坛与插件市场均由 OlivOS-Team 运营，论坛插件市场版块中发布的插件会先行原样归档；这仅用于本仓库与 OlivOS 插件市场展示、分发你在论坛发布的 OPK 版本；
- 你随时可以认领插件、更新信息，或要求下架：我们会删除或停用对应 Release，并同步下架市场条目。

**本仓库顶层的许可证不适用于任何归档插件 OPK 或其中源码。**

## 2. 本仓库自身的基础设施

范围：

- `scripts/`（元数据校验与 Release 校验脚本）
- `.github/`（工作流与 Issue 模板）
- `templates/`（模板）
- 说明文档与维护者整理的市场展示元数据

本仓库基础设施采用 **MIT License**（顶层 `LICENSE` 文件待添加）。它只覆盖上述脚本、模板与文档，便于其他镜像、发布工具或插件作者复用校验脚本与模板，不引入 GPL/AGPL 的传染性；**该许可证不适用于任何归档插件的 OPK 或源码**。

## 3. 建议的最终组合

1. 顶层 `LICENSE`：MIT（仅覆盖第 2 节仓库基础设施）；
2. 顶层 `NOTICE.md` 或 README 许可证章节：明确“不适用于第三方插件 OPK”；
3. 每个插件的 `provenance.json`：记录 `original_license`、`archive_basis`、`claim_status` 等信息；
4. 原作者提供的 `LICENSE` / `NOTICE` 原样保留在 `plugins/<namespace>/`。
