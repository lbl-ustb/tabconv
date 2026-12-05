# tabconv

[![CI](https://github.com/lbl-ustb/tabconv/actions/workflows/ci.yml/badge.svg)](https://github.com/lbl-ustb/tabconv/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/lbl-ustb/tabconv)](https://github.com/lbl-ustb/tabconv/releases)
[![Python](https://img.shields.io/badge/python-%3E%3D3.11-blue)](https://github.com/lbl-ustb/tabconv/blob/main/pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/lbl-ustb/tabconv/blob/main/LICENSE)

`tabconv` 是一个简单的 Python 命令行工具，用于在 **CSV 表格**和 **JSON 对象数组**之间转换数据。它专注于一个明确的小需求：可靠地转换扁平表格，并在输入不完整或格式错误时给出可理解的提示，而不是静默丢失数据。

本项目是 OSSDT-26 课程的个人课程项目，使用独立仓库从零开发。

## 功能

- CSV → JSON：保留字符串、前导零、中文、带引号的分隔符和字段内换行。
- JSON → CSV：按字段首次出现的顺序合并表头，支持字符串、数字、布尔值和 `null`。
- 自动根据 `.csv` / `.json` 扩展名推断格式，也支持显式指定。
- 支持文件、标准输入和标准输出，便于接入 shell 管道。
- 支持逗号、分号、Tab 等单字符分隔符，以及 JSON 缩进设置。
- 对重复表头、字段数量不一致、非法 JSON、嵌套对象和读写失败提供明确错误信息。
- 运行时只使用 Python 标准库，无第三方运行时依赖。

## 环境与安装

需要 **Python 3.11+**。推荐使用 [uv](https://docs.astral.sh/uv/getting-started/installation/)。

### 从 GitHub Release 安装

```bash
uv tool install https://github.com/lbl-ustb/tabconv/releases/download/v0.1.0/tabconv-0.1.0-py3-none-any.whl
tabconv --version
```

### 从源码安装

```bash
git clone --branch v0.1.0 https://github.com/lbl-ustb/tabconv.git
cd tabconv
uv sync --locked
uv run tabconv --version
```

如需在环境中直接使用 `tabconv` 命令，可执行 `source .venv/bin/activate`；也可以始终使用 `uv run tabconv`，无需手动激活虚拟环境。

## 快速开始

仓库提供了 [`examples/people.csv`](examples/people.csv) 和 [`examples/people.json`](examples/people.json)。

### CSV 转 JSON

```bash
uv run tabconv examples/people.csv
```

输出：

```json
[
  {
    "name": "小明",
    "role": "学生",
    "city": "北京"
  },
  {
    "name": "Li, Ming",
    "role": "工程师",
    "city": "上海"
  }
]
```

写入文件：

```bash
uv run tabconv examples/people.csv people.json
```

### JSON 转 CSV

```bash
uv run tabconv people.json people.csv
```

### 使用管道

从 stdin 读取时必须用 `--from` 指定输入格式；输出到 stdout 时默认转换为另一种格式：

```bash
printf 'name,score\n小明,95\n' | uv run tabconv --from csv -
cat people.json | uv run tabconv --from json - > restored.csv
```

### 其他选项

```bash
# 分号分隔的 CSV
uv run tabconv --delimiter ';' input.csv output.json

# Tab 分隔文件
uv run tabconv --delimiter '\t' input.csv output.json

# 紧凑一些的 JSON 输出
uv run tabconv --indent 0 input.csv output.json

uv run tabconv --help
```

## 数据约定与限制

| 项目 | 约定 |
| --- | --- |
| CSV 表头 | 必须存在，列名不能为空或重复 |
| CSV 数据值 | 全部保留为字符串，包括数字和前导零 |
| CSV 行 | 字段数量必须与表头一致；空行会忽略 |
| JSON 顶层 | 必须是**非空对象数组** |
| JSON 字段 | 所有对象的字段按首次出现顺序合并为 CSV 表头 |
| 缺失字段 / `null` | 输出为空 CSV 单元格 |
| 布尔值 | 输出为小写 `true` / `false` |
| 嵌套对象或数组 | 不支持，会返回错误，避免不确定的扁平化方式 |
| 文件编码 | 按 UTF-8 读取和写入；输入可带 UTF-8 BOM，输出不添加 BOM |
| 同名输入输出 | 拒绝覆盖输入文件 |

转换失败时，错误写入 stderr，进程退出码为 `1`；参数解析错误由 argparse 返回退出码 `2`。例如：

```console
$ uv run tabconv missing.csv
tabconv: error: Cannot read 'missing.csv': [Errno 2] No such file or directory: 'missing.csv'.
```

## 开发与验证

```bash
git clone https://github.com/lbl-ustb/tabconv.git
cd tabconv
uv sync --locked --all-extras --dev
uv run pre-commit install

# 质量检查和测试
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run pre-commit run --all-files

# 构建 wheel 和 sdist
uv build

# 以模块方式运行
uv run python -m tabconv examples/people.csv
```

测试覆盖正常转换、中文、引号与换行、字段合并、空值、非法输入和 CLI 读写错误。`pyproject.toml` 要求分支覆盖率不低于 95%；v0.1.0 本地及 CI 的测试结果为 **48 个测试通过、语句与分支覆盖率 100%**。

CI 在 Python 3.11、3.12、3.13、3.14 的全新 Ubuntu 环境中执行 `uv sync --locked`，并在独立任务中运行 pre-commit、构建以及 wheel/sdist 安装后的冒烟测试。工作流见 [`.github/workflows/ci.yml`](.github/workflows/ci.yml)，历史结果见 [Actions](https://github.com/lbl-ustb/tabconv/actions/workflows/ci.yml)。

## 项目结构

```text
src/tabconv/
├── converter.py   # 纯转换函数与数据校验
├── cli.py         # 参数解析、格式推断、文件与管道 I/O
└── errors.py      # 统一的 ConversionError
tests/
├── test_converter.py
├── test_cli.py
└── smoke_test.py  # 构建产物安装后的独立验证
examples/          # 可直接运行的输入示例
```

## 版本与发布

当前版本：**v0.1.0**。版本变化见 [CHANGELOG.md](CHANGELOG.md)，发布页和可安装构建产物见 [GitHub Release](https://github.com/lbl-ustb/tabconv/releases/tag/v0.1.0)。

## 开源与第三方许可

本项目使用 [MIT License](LICENSE)，允许使用、修改和再分发，但须保留版权和许可声明。贡献流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。

运行时没有第三方依赖；构建、测试和 CI 工具的许可证核查结果见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。示例数据为虚构内容，没有引用外部数据或图片。

## 工具使用说明

本项目使用 Coding Agent **WorkBuddy** 辅助生成项目骨架、转换实现、测试、CI 配置和文档，并由它在本机实际执行安装、测试、质量检查和构建命令。没有使用 AI 生成或伪造提交记录、CI 结果和 Release。

人工核查方式：

1. 阅读 `src/tabconv/converter.py` 和 `src/tabconv/cli.py`，对照“数据约定与限制”确认行为；
2. 按“开发与验证”中的命令从锁文件重建环境，独立运行测试和示例；
3. 在 GitHub 上核对 Commit、PR、Actions 日志、Tag 与 Release 是否对应同一代码版本；
4. 修改一个测试输入（例如缺少一列或传入嵌套 JSON），确认错误处理符合预期。
