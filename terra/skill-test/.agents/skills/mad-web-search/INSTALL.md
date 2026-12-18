# Agent installation instructions

Perform permitted steps independently; ask the user only if permission or missing prerequisites genuinely require it. Locate the source directory containing this file; call its absolute path `SOURCE`. Determine the harness and requested scope. For OpenCode, use `<project>/.agents/skills/mad-web-search` for project scope or `~/.agents/skills/mad-web-search` for user scope. For another harness, consult its current documentation to verify that it discovers `.agents/skills` at the chosen scope; do not assume compatibility. Do not alter agent configuration.

Check `uv --version` and `python3 --version` (Python >=3.10); on Windows check `py -3 --version`. If uv or compatible Python is missing, report the blocker and point to https://docs.astral.sh/uv/getting-started/installation/ and https://www.python.org/downloads/; do not silently install system software. Network access to package indexes is needed for setup and search services for verification.

For POSIX, set `SOURCE` and `DEST` to absolute paths (with final component `mad-web-search`). The following refuses existing destinations, preserving other installations. Inspect an existing destination and report a conflict rather than overwriting it. Copy the complete source, excluding generated files:

```sh
SOURCE="/absolute/path/to/mad-web-search"
DEST="/absolute/path/to/project/.agents/skills/mad-web-search"
test -f "$SOURCE/SKILL.md" && test ! -e "$DEST" && test ! -L "$DEST" || exit 1
mkdir -p "$(dirname "$DEST")"
mkdir "$DEST" || exit 1
(cd "$SOURCE" && tar --exclude='./.venv' --exclude='./.cache' --exclude='./.test-install' --exclude='./__pycache__' --exclude='./.git' --exclude='__pycache__' -cf - .) | (cd "$DEST" && tar -xf -)
UV_CACHE_DIR="$DEST/.cache/uv" uv sync --project "$DEST" --locked --no-python-downloads
"$DEST/.venv/bin/python" -c 'import sys, ddgs; print(sys.prefix); print(ddgs.__file__)'
"$DEST/.venv/bin/python" "$DEST/scripts/search.py" 'Python asyncio TaskGroup documentation' --limit 3
```

Confirm both paths printed by Python are under `$DEST/.venv`, the search exits 0 and returns valid JSON with usable results, and the harness lists/loads `mad-web-search` from `$DEST`. An empty result is not proof of live search. OpenCode may need a new session for discovery; inspect skill permissions and duplicate IDs if missing. A search service failure is a blocker to live verification, not proof the install is broken. Report scope, path, versions, isolation, live search and discovery outcomes, and any blockers. Running setup again is safe: rerun only `uv sync` in the existing confirmed installation; it reuses its environment.

Windows: copy all source files except `.venv`, `.cache`, `.test-install`, `.git`, and `__pycache__` to the harness's `mad-web-search` directory using a non-overwriting copy. Run `uv sync --project <DEST> --locked --no-python-downloads` with `UV_CACHE_DIR` set to `<DEST>\.cache\uv` for that command, then use `<DEST>\.venv\Scripts\python.exe` for the same checks. Do not copy a preexisting virtualenv between machines.

`npx skills add <local-path> --skill mad-web-search` is a possible alternative for compatible harnesses (Node >=22.20 and the skills CLI required only during installation); inspect its selected scope and verify all scripts, `pyproject.toml`, and `uv.lock` are present, then run setup and verification above. Its behavior is not verified here; CLI telemetry is separate from this project. Prefer the explicit copy when uncertain.

## Update and remove

For updates, preserve local modifications: compare the installed directory to the new source, back it up or request approval before replacement, and never overwrite an unrelated skill. Copy a clean version to a new staging directory, initialize it and verify it; only swap it into place when authorized, preserving a rollback. Do not copy environments. To uninstall, confirm the exact owned installation path and remove only that `mad-web-search` directory (including its `.venv` and `.cache`); do not remove the parent skills directory or other skills.

## Optional OpenCode native tool

No adapter is shipped. OpenCode's custom-tool/plugin APIs vary between versions and introduce harness-specific installation and maintenance; the standard skill plus shell command is the supported integration. A future adapter should invoke this same command using an argument array, never interpolate a shell string.
