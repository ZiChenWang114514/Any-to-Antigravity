<p align="center">
  <picture>
    <source media="(max-width: 680px)" srcset="./assets/readme/hero-mobile.svg">
    <img src="./assets/readme/hero.svg" width="100%" alt="Any-to-Antigravity connects compatible coding harnesses to exact Google Antigravity CLI conversations">
  </picture>
</p>

<p align="center"><strong>English</strong> · <a href="./README.zh-CN.md">简体中文</a></p>

<p align="center">
  <a href="https://github.com/ZiChenWang114514/Any-to-Antigravity/actions/workflows/ci.yml"><img src="https://github.com/ZiChenWang114514/Any-to-Antigravity/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  · Windows · Python 3.11+ · MIT
</p>

# Any-to-Antigravity

Connect any compatible coding harness to the local [Google Antigravity CLI](https://antigravity.google/docs/cli/). The adapter sends long or multiline tasks through AGY's streaming JSON interface, returns one stable JSON object, and resumes an exact `conversation_id` in the requested workspace.

It uses the user's existing Antigravity installation and cached Google account session. It does not install AGY, copy credentials, change account settings, or silently select a different model.

## Proof first

```powershell
python .\scripts\antigravity_session.py status --json
```

The status command verifies the AGY version, live model catalog, `gemini-3.7-flash-high` availability, and the CLI flags required for streaming JSON, model pinning, and exact conversations.

## How it works

```text
Any compatible harness
        │
        ▼
scripts/antigravity_session.py
        │  AGY stream-json + explicit model
        ▼
Exact Antigravity conversation in the requested workspace
```

The Python adapter is the portable interface. `$codex-antigravity-session` is an optional Codex Skill wrapper around the same commands.

## Install

```powershell
git clone https://github.com/ZiChenWang114514/Any-to-Antigravity.git `
  "$env:USERPROFILE\.codex\skills\codex-antigravity-session"
```

Other harnesses can clone the repository anywhere and call `scripts/antigravity_session.py` directly.

## First successful run

```powershell
python .\scripts\antigravity_session.py invoke `
  --workdir C:\path\to\repo `
  --prompt "Inspect this repository and summarize its test commands." `
  --model gemini-3.7-flash-high `
  --effort high `
  --mode plan `
  --json
```

The adapter pins the model. AGY reports that model in its `init` event, so `requested_model` and `actual_model` can be compared directly.

## Exact conversation resume

```powershell
python .\scripts\antigravity_session.py resume `
  --workdir C:\path\to\repo `
  --session-id <conversation-id> `
  --prompt "Continue from the previous result." `
  --model gemini-3.7-flash-high `
  --json
```

The adapter never substitutes `--continue` for the supplied ID. AGY restores the project associated with that conversation while the adapter preserves the explicit working directory.

## Machine-readable contract

Every command accepts `--json`. Shared fields are:

```text
schema_version · ok · target · command · provider · workdir
session_id · requested_model · actual_model · result · warnings · error
```

Success uses exit code `0`; execution or verification failure uses `1`; invalid adapter arguments use `2`.

## Verification

```powershell
python -m unittest discover -s tests -v
python .\scripts\antigravity_session.py smoke-test `
  --model gemini-3.7-flash-high --effort high --json
```

Unit tests use simulated AGY events and require no account. The real Smoke Test creates a temporary Git workspace in `plan` mode, then verifies a new conversation, exact resume, the requested and actual model, response markers, and zero tool calls.

Verified locally on 2026-08-28 with AGY `1.1.22`: `gemini-3.7-flash-high` returned the expected new-session and resume markers under the same exact conversation ID.

## Model selection

`agy models` currently exposes Gemini Flash and Pro routes plus selected Claude and GPT-OSS routes. Only `gemini-3.7-flash-high` is claimed as tested here. Run `status` and a fresh Smoke Test before documenting another route as verified.

## Operational notes

- `plan` is the default mode for inspection and response-only work.
- Choose `accept-edits` only for authorized file changes.
- `--dangerously-skip-permissions` is available as an explicit adapter flag and should be reserved for a trusted task in a controlled workspace.
- The adapter passes prompts through stdin, avoiding shell argument limits and multiline parsing differences.
- Authentication data is never included in the JSON result.
- Review actual file changes and project tests after an agentic task.

## Related adapters

| Repository | Target |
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

## License

MIT. This independent adapter is not affiliated with or endorsed by Google.

