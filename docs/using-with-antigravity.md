# Using qtachyon with Antigravity

This guide describes how to configure and execute the `qtachyon` skill chain inside Google's **Antigravity IDE**.

## 1. Skill Auto-Discovery

Antigravity automatically scans the `skills/` directory for any YAML-described `SKILL.md` documents. 

By having the following structure:
- `skills/qtachyon-formulator/SKILL.md`
- `skills/qtachyon-problem-spec/SKILL.md`
- `skills/qtachyon-encoder/SKILL.md`
- `skills/qtachyon-inspector-report/SKILL.md`

Antigravity registers these four capabilities as primary agent directives.

## 2. Dispatch Triggers

To invoke a specific stage in the pipeline via the chat interface:

| Step | User Prompt Trigger | Invoked Skill |
|---|---|---|
| 1 | "build a QUBO for [problem]" | `qtachyon-formulator` |
| 2 | "lock down the spec" | `qtachyon-problem-spec` |
| 3 | "build it" or "encode it" | `qtachyon-encoder` |
| 4 | "audit the build" or "inspect this" | `qtachyon-inspector-report` |

## 3. Human-in-the-Loop Pauses

Each skill executes one logical stage, writes its deterministic artifact, and then **stops**. Control is returned to the developer before proceeding to the next stage. This allows you to audit the mathematical formulation before generating code or invoking classical verification samplers.
