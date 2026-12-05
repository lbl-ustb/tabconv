# 第三方依赖与素材许可说明

核查日期：2026-12-05。

## 运行时与发布包

tabconv 的运行时代码只使用 Python 标准库，`pyproject.toml` 的 `dependencies` 为空。发布 wheel 不会打包下列开发工具。项目代码和示例数据均以仓库的 MIT License 发布；示例中的人物和城市均为虚构测试数据，没有复制外部数据、图片或文档。

## 构建与开发工具

以下工具只用于构建、测试或质量检查，不作为 tabconv 的运行时依赖随 wheel 分发。

| 工具 | 用途 | 许可证 | 核查来源 |
| --- | --- | --- | --- |
| uv / uv_build | 环境管理、锁文件和构建后端 | MIT OR Apache-2.0 | [PyPI 元数据](https://pypi.org/pypi/uv/json)、[许可证目录](https://github.com/astral-sh/uv) |
| pytest | 测试 | MIT | [PyPI 元数据](https://pypi.org/pypi/pytest/json) |
| pytest-cov | 覆盖率 | MIT | [PyPI 元数据](https://pypi.org/pypi/pytest-cov/json) |
| Ruff | lint 和格式化 | MIT | [PyPI 元数据](https://pypi.org/pypi/ruff/json) |
| pre-commit | Git 钩子管理 | MIT | [PyPI 元数据](https://pypi.org/pypi/pre-commit/json) |
| pre-commit-hooks | 通用文件检查 | MIT | [LICENSE](https://github.com/pre-commit/pre-commit-hooks/blob/main/LICENSE) |
| ruff-pre-commit | Ruff 官方钩子封装 | Apache-2.0 | [LICENSE](https://github.com/astral-sh/ruff-pre-commit/blob/main/LICENSE) |

间接开发依赖及其准确版本记录在 `uv.lock` 中；它们同样只存在于开发环境，不随发布包分发。

## CI 引用

工作流通过提交哈希固定了 `actions/checkout`（MIT）和 `astral-sh/setup-uv`（MIT）的版本，避免跟随可变的分支引用。这些 Action 只在 GitHub Actions 构建过程中执行，不进入软件发布包。
