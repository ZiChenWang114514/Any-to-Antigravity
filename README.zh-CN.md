<p align="center">
  <picture>
    <source media="(max-width: 680px)" srcset="./assets/readme/hero-mobile.svg">
    <img src="./assets/readme/hero.svg" width="100%" alt="Any-to-Antigravity 将兼容的编码 Harness 连接到准确的 Google Antigravity CLI 会话">
  </picture>
</p>

<p align="center"><a href="./README.md">English</a> · <strong>简体中文</strong></p>

<p align="center">
  <a href="https://github.com/ZiChenWang114514/Any-to-Antigravity/actions/workflows/ci.yml"><img src="https://github.com/ZiChenWang114514/Any-to-Antigravity/actions/workflows/ci.yml/badge.svg" alt="CI 状态"></a>
  · Windows · Python 3.11+ · MIT
</p>

# Any-to-Antigravity

让任意兼容的编码 Harness 调用本机 [Google Antigravity CLI](https://antigravity.google/docs/cli/)。适配器通过 AGY 的流式 JSON 接口发送长任务或多行任务，返回一个稳定 JSON 对象，并在指定工作目录中继续准确的 `conversation_id`。

项目沿用用户现有的 Antigravity 安装和 Google 账号缓存会话，不安装 AGY、不复制凭据、不更改账号设置，也不会静默选择其他模型。

## 先确认状态

```powershell
python .\scripts\antigravity_session.py status --json
```

状态命令会检查 AGY 版本、实时模型目录、`gemini-3.7-flash-high` 可用性，以及流式 JSON、模型固定和准确会话所需的 CLI 参数。

## 工作方式

```text
任意兼容 Harness
        │
        ▼
scripts/antigravity_session.py
        │  AGY stream-json + 显式模型
        ▼
指定工作目录中的准确 Antigravity 会话
```

Python 脚本是可移植接口；`$codex-antigravity-session` 是调用同一组命令的可选 Codex Skill。

## 安装

```powershell
git clone https://github.com/ZiChenWang114514/Any-to-Antigravity.git `
  "$env:USERPROFILE\.codex\skills\codex-antigravity-session"
```

其他 Harness 可以将仓库克隆到任意目录，然后直接调用 `scripts/antigravity_session.py`。

## 首次调用

```powershell
python .\scripts\antigravity_session.py invoke `
  --workdir C:\path\to\repo `
  --prompt "检查此仓库并总结测试命令。" `
  --model gemini-3.7-flash-high `
  --effort high `
  --mode plan `
  --json
```

适配器会固定模型；AGY 在 `init` 事件中报告实际模型，因此可以直接比较 `requested_model` 与 `actual_model`。

## 准确续接会话

```powershell
python .\scripts\antigravity_session.py resume `
  --workdir C:\path\to\repo `
  --session-id <conversation-id> `
  --prompt "继续上一轮任务。" `
  --model gemini-3.7-flash-high `
  --json
```

适配器不会用最近会话替换用户提供的 ID。AGY 会恢复该会话关联的项目，同时适配器保留明确指定的工作目录。

## 机器可读接口

每个命令都接受 `--json`，公共字段为：

```text
schema_version · ok · target · command · provider · workdir
session_id · requested_model · actual_model · result · warnings · error
```

成功退出码为 `0`，调用或验证失败为 `1`，参数无效为 `2`。

## 验证

```powershell
python -m unittest discover -s tests -v
python .\scripts\antigravity_session.py smoke-test `
  --model gemini-3.7-flash-high --effort high --json
```

单元测试使用模拟 AGY 事件，不需要账号。真实 Smoke Test 会创建临时 Git 工作目录并使用 `plan` 模式，随后验证新会话、准确续接、请求模型、实际模型、响应标记和零工具调用。

2026-08-28 已使用 AGY `1.1.22` 完成本机验证：`gemini-3.7-flash-high` 在同一个准确 conversation ID 下返回新会话和续接标记。

## 模型选择

`agy models` 当前提供 Gemini Flash、Gemini Pro，以及部分 Claude 和 GPT-OSS 路由。本项目目前只把 `gemini-3.7-flash-high` 标记为真实通过；其他路由需要先运行 `status` 和新的 Smoke Test。

## 使用说明

- `plan` 是检查和只回复任务的默认模式。
- 经用户授权修改文件时选择 `accept-edits`。
- `--dangerously-skip-permissions` 只能由调用者显式启用，并应限制在可信任务与可控工作目录中。
- 适配器通过 stdin 传递提示词，避免命令行长度和多行解析差异。
- JSON 结果不会包含认证信息。
- 代理完成编码后，仍需检查真实文件修改与项目测试。

## 相关项目

| 仓库 | 目标 Harness |
|---|---|
| [Any-to-OpenCode](https://github.com/ZiChenWang114514/Any-to-OpenCode) | OpenCode |
| [Any-to-Grok-Build](https://github.com/ZiChenWang114514/Any-to-Grok-Build) | Grok Build |
| [Any-to-Kimi-Code](https://github.com/ZiChenWang114514/Any-to-Kimi-Code) | Kimi Code |
| [Any-to-ZCode](https://github.com/ZiChenWang114514/Any-to-ZCode) | ZCode / GLM |
| [Any-to-DeepSeek-Harness](https://github.com/ZiChenWang114514/Any-to-DeepSeek-Harness) | DeepSeek Harness |
| [Any-to-Codex](https://github.com/ZiChenWang114514/Any-to-Codex) | Codex CLI |
| [Any-to-Claude-Code](https://github.com/ZiChenWang114514/Any-to-Claude-Code) | Claude Code |
| [Any-to-Pi](https://github.com/ZiChenWang114514/Any-to-Pi) | Pi |
| [Any-to-Antigravity](https://github.com/ZiChenWang114514/Any-to-Antigravity) | Google Antigravity CLI |

## 许可证

MIT。本项目是独立适配器，与 Google 没有关联，也未获得 Google 的官方背书。

