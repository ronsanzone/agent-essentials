@~/code/agent-essentials/personal/AGENTS.md

# Claude Code specifics

- "How does X work" or "trace the flow through X" → the `codebase-analyzer` subagent. `Explore` only for open-ended browsing.
- Load the `executor-usage` skill before the first Executor call.
