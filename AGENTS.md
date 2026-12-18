# Agent Skills

- Use `.agents/skills/` instead of `.opencode/skills/` when building or installing project-local skills.

# Model Workspaces

- Keep `terra/` and `sol/` as separate workspaces for builds by different models. Work only in the assigned workspace; do not modify or overwrite the other model's files.
- Each workspace may contain a `skill-test/` project for testing its own build with OpenCode. Install test skills under `skill-test/.agents/skills/`, and keep its files and dependencies separate from the other workspace and existing global agent configuration.
- Run automated installation and integration tests in the assigned workspace's `skill-test/` directory as needed during development. Preserve unrelated files, and leave the directory in the state requested by the user.
- If the shared OpenCode service does not expose the configured Ito models, run the test project with `opencode --standalone` (or its local `./opencode-ito` launcher). This uses the current user configuration without copying credentials or changing the shared service; verify availability with `opencode models --standalone`.

# Agent Instructions

- Do not use the `gh` command in this repository. It authenticates as the wrong GitHub account. Use the repository's configured Git/SSH identity for Git operations instead.
