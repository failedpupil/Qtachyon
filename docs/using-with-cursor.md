# Using qtachyon with Cursor

This guide describes how to execute the `qtachyon` workflow in the **Cursor** AI-assisted editor.

## 1. Context Loading

Ensure Cursor's indexing is active on the workspace. When prompting Cursor:
- Use the `@` symbol to reference `AGENTS.md` and the appropriate `SKILL.md` file.
- Example: "According to @SKILL.md and @qubo-problem-brief.md, lock down the spec."

## 2. Terminal Commands

Use the integrated Cursor terminal to compile, inspect, and visualize QUBO formulations:
- Compile: `qtachyon build aerospace.satellite_power`
- Inspect: `qtachyon inspect qubo_build`
- Export: `qtachyon export qubo_build --to lp`
