# Using qtachyon with Claude.ai

This guide outlines how to use the `qtachyon` skill templates with **Claude.ai** projects or standard web chat.

## 1. Projects Setup

1. Create a new Project on Claude.ai.
2. Upload the `skills/` folder or individual `SKILL.md` files as part of the project's knowledge documents.
3. Upload `AGENTS.md` to define trigger instructions.

## 2. In-Chat Execution

When interacting with Claude.ai:
- Feed the current stage artifact (e.g. `qubo-spec.md`) as file attachment.
- Instruct Claude to execute the corresponding skill from the project knowledge.
- Copy the generated text blocks or code files back to your local environment.
- Respect the hand-off contract and pause after each step for review.
