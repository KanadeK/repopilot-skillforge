# v0.1.0

## Highlights

- 发布 RepoPilot Skillforge MVP：一个本地 CLI，用于把仓库扫描结果转成 AI agent 可使用的指导文件、技能和命令地图。
- 支持 Python、Node 和 Rust 三类 MVP 生态，未知仓库会生成低置信度的安全兜底结果。
- 提供 `doctor` 检查，通过源文件指纹识别生成文件是否过期。

## Included

- `repopilot scan <path>`：输出结构化 `analysis.json` 风格的仓库分析。
- `repopilot generate <path>`：生成 `AGENTS.generated.md`、review/release skills、`commands.md` 和 `analysis.json`。
- `repopilot doctor <path>`：验证生成文件是否存在、可解析且与当前输入一致。
- 包内模板、Pydantic 数据模型、Typer CLI、pytest 测试套件、fixture 和 golden 输出。
- README、CONTRIBUTING、MIT LICENSE、GitHub Actions CI、bug/feature issue templates。
- 可复现 demo：`scripts/demo.sh` 会生成 `media/demo.png`。
- Release 打包脚本：`scripts/build_release.sh` 会生成 `release/repopilot-skillforge-v0.1.0.tar.gz`。

## Testing

- `bash scripts/bootstrap.sh`
- `bash scripts/check.sh`
- `bash scripts/test.sh`
- `bash scripts/build.sh`
- `bash scripts/demo.sh`
- `bash scripts/build_release.sh`

## Limitations

- 目前只支持 Python、Node、Rust 三个生态的基础 manifest 检测。
- 命令推断以 manifest 和少量约定为依据，不读取完整 CI 历史。
- 低置信度场景会优先留空命令字段，避免生成危险或误导性的操作。
