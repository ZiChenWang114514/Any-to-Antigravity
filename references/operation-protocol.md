# Antigravity operation protocol

## Public commands

- `status`: inspect the AGY executable, version, model catalog, and required flags without exposing credentials.
- `invoke`: start a new headless conversation in an explicit workspace.
- `resume`: continue one exact `conversation_id` in its original workspace.
- `smoke-test`: verify a new conversation and exact continuation in a temporary Git workspace.

## Stable JSON envelope

Every command emits one object containing:

`schema_version`, `ok`, `target`, `command`, `provider`, `workdir`, `session_id`, `requested_model`, `actual_model`, `result`, `warnings`, and `error`.

Additional fields may include `requested_effort`, `actual_effort`, `tool_call_count`, `usage`, `duration_seconds`, and effective permission metadata.

## Exit codes

- `0`: success.
- `1`: invocation or verification failure.
- `2`: invalid adapter arguments.

## Session rules

- Use the `conversation_id` returned by AGY; never substitute the most recent conversation.
- Pass prompts through AGY stream input so long or multiline tasks do not depend on shell argument parsing.
- Read the actual model from the stream `init` event when `--model` is pinned.
- Treat a successful process with a non-`SUCCESS` result event as a failed invocation.
- Review file changes and project tests after authorized agentic work.

