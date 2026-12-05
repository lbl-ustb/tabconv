# Changelog

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 的记录方式，版本号遵循语义化版本规范。

## [0.1.0] - 2026-12-05

### Added

- CSV 到 JSON 对象数组的转换，保留字符串、中文和带引号字段。
- JSON 对象数组到 CSV 的转换，支持有序合并字段、标量格式化和空值处理。
- 对空输入、重复表头、字段数量不一致、非法 JSON、嵌套值和读写失败的明确错误提示。
- `tabconv` 命令及 `python -m tabconv` 入口，支持格式推断、stdin/stdout、自定义分隔符和 JSON 缩进。
- 48 个 pytest 测试，语句和分支覆盖率均为 100%。
- Ruff、pre-commit、uv.lock 和多版本 Python GitHub Actions CI。
- MIT 许可证、贡献指南、示例和第三方许可说明。

[0.1.0]: https://github.com/lbl-ustb/tabconv/releases/tag/v0.1.0
