# Cost

deepseek-code is a client for the DeepSeek API. You pay DeepSeek's per-token
rates and nothing else — there is no subscription, no markup and no backend.

**For current prices, see
[DeepSeek's pricing page](https://api-docs.deepseek.com/quick_start/pricing).**
Rates and model names change often, so this file deliberately does not quote
them.

## What drives your bill

An agent loop spends tokens on three things:

1. **The system prompt and project context** — sent on every turn.
2. **Tool results** — file contents and command output the agent reads back.
3. **The model's replies** — including the tool calls it emits.

Long files and long sessions cost more. `--max-turns` caps how many turns a
single task can take.

## Measuring your own spend

The client tracks token usage per session. DeepSeek's dashboard shows the
authoritative number for your account.

## What this file used to say

Earlier versions of this file quoted a "100x cheaper" comparison and task
completion rates from "internal testing across 100 common coding tasks". Those
numbers were not reproducible and have been removed. If you want a comparison,
run the same task with both tools on your own code and count the tokens.
