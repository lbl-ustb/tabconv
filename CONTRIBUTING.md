# 贡献指南

感谢你关注 tabconv。这个项目保持小范围、可测试的 CSV/JSON 转换功能。

## 开发环境

需要 Python 3.11 或更高版本，以及 [uv](https://docs.astral.sh/uv/)。

```bash
git clone https://github.com/lbl-ustb/tabconv.git
cd tabconv
uv sync --locked --all-extras --dev
uv run pre-commit install
```

`uv.lock` 是可复现环境的依据。不要提交 `.venv/`、构建缓存或测试缓存。

## 修改流程

1. 先在 Issue 中说明要解决的问题；如果是行为变化，先讨论输入、输出和错误处理约定。
2. 从最新 `main` 创建功能分支。
3. 为实现的功能添加测试，包括正常情况、边界和错误输入。
4. 提交前运行：

   ```bash
   uv run pre-commit run --all-files
   uv run pytest
   uv build
   ```

5. 提交 PR，说明修改动机、行为变化和验证结果。CI 必须全部通过。

提交信息使用清晰的英文祈使句，可添加 `feat:`、`fix:`、`test:`、`docs:` 或 `chore:` 前缀。不要为了数量创建无意义提交。

## 依赖与安全

项目运行时只使用 Python 标准库。新增运行时依赖会显著改变安装与审计范围，因此必须先在 Issue 中讨论。不要直接修改 `uv.lock`；依赖变化通过 uv 命令生成并单独说明。

请通过 GitHub Issue 报告普通问题。不要公开提交包含密码、Token 或个人数据的复现文件。

## 许可证

贡献代码默认以本仓库的 MIT License 发布。新增第三方代码、数据或许可证不兼容的素材前，请先说明来源和许可条件。
