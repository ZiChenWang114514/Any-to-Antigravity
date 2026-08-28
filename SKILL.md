---
name: codex-antigravity-session
description: 在用户要求检查、启动、继续或排查本机 Google Antigravity CLI 会话，或希望让其他编码助手调用 Antigravity 时使用；覆盖 AGY 非交互 JSON、准确 conversation ID、模型核验和隔离 Smoke Test。不用于安装、升级、登录或操作 Antigravity IDE 图形界面。
---

# Antigravity Session

将 Google Antigravity CLI 作为可由任意兼容 Harness 调用的本机编码协作者。开始前确认工作目录、任务内容、已有修改和验证命令。

## 状态检查

```powershell
python <skill-dir>\scripts\antigravity_session.py status --json
```

结果需要确认 AGY 版本、模型目录、`gemini-3.7-flash-high` 可用性，以及 JSON、准确会话和模型固定参数。状态检查不会显示凭据；真实认证通过 Smoke Test 验证。

## 调用与继续

```powershell
python <skill-dir>\scripts\antigravity_session.py invoke `
  --workdir <repo> --prompt-file <task.txt> `
  --model gemini-3.7-flash-high --json

python <skill-dir>\scripts\antigravity_session.py resume `
  --workdir <repo> --session-id <conversation_id> `
  --prompt-file <next.txt> --model gemini-3.7-flash-high --json
```

适配器使用 AGY 的 `stream-json` 接口，从 `init` 事件读取实际模型，从 `result` 事件读取最终回答，并统计真实工具步骤。继续任务必须同时提供原工作目录和准确 conversation ID。

## 真实测试

首次使用或 AGY 更新后运行：

```powershell
python <skill-dir>\scripts\antigravity_session.py smoke-test `
  --model gemini-3.7-flash-high --json
```

测试在临时 Git 目录中使用 `plan` 模式，验证新会话、准确续接、请求模型、实际模型和零工具调用。

## 操作要求

- 仅在用户指定的目录执行任务，保留原有文件与无关修改。
- 未经用户明确要求，不安装、升级、登录、提交、推送、发布或更改全局配置。
- 默认使用 `plan` 模式；需要写入时由用户选择 `accept-edits`，高权限自动许可只能由用户明确启用。
- 超时后检查准确 conversation ID 的状态，再决定是否继续，避免重复发送同一任务。
- 完成编码后检查真实文件差异与项目测试，不能只依赖最终文字或退出码。

