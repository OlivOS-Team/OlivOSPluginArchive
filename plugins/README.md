# plugins

本目录用于存放论坛「插件市场」版块延伸归档的插件元数据。每个插件对应一个目录，目录名就是你的插件 `namespace`（大小写敏感）：

```text
plugins/
└── <namespace>/
    ├── olivos-plugin.json   # 你的插件在市场中的展示信息
    ├── provenance.json      # 归档来源、认领状态与 OPK 校验信息
    └── README.md            # 可选：你的使用说明或原帖摘录
```

- 如果你的插件已经在这里归档，欢迎阅读根目录 [README.md](../README.md) 与 [CONTRIBUTING.md](../CONTRIBUTING.md)，通过作者认领 Issue 补充信息、更新版本或申请下架；
- 如果你的插件尚未归档，可以提交归档申请或直接按模板提交 PR；
- 本目录**不允许**存放 `.opk`、源码或压缩包；你的 OPK 原文件只通过 GitHub Releases 发布；
- 本目录只放归档侧的 `olivos-plugin.json`（manifest）与 `provenance.json` 等元数据；市场登记条目 `entry.json` 由维护者在 [OlivOSPluginHub](https://github.com/OlivOS-Team/OlivOSPluginHub) 仓库维护，不要提交到这里；
- 你可以复制 `templates/` 下的模板填写；
- 本地校验（需要同级目录存在 `OlivOSPluginHub`）：

```bash
python scripts/validate_archive.py --all --market-root ../OlivOSPluginHub
```
