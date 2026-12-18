# mad-web-search

A small Agent Skills utility for one requested public web search: agent -> `SKILL.md` -> local Python command -> DDGS -> public search engines. The agent chooses queries and evaluates results; this skill does not fetch pages, synthesize, or run follow-up searches. No keys, MCP, daemon, browser, or Node runtime are needed.

## Install

Requires Python 3.10+, uv, network access, and a POSIX shell for the examples. Tell your coding agent: “Read `INSTALL.md` in this directory and install this skill for my harness.” It selects a scope, copies the entire directory, initializes and verifies it without editing configuration. OpenCode project and user skill paths are documented in `INSTALL.md`. Other Agent Skills harnesses are structurally compatible where they provide shell execution and the skill base path; validate their discovery behavior. A local source directory suffices; publication is not required. `npx skills add` is optional and unverified; see `INSTALL.md`.

Manual OpenCode project installation (replace both absolute paths and choose a destination that does not exist):

```sh
SOURCE="/absolute/path/to/mad-web-search"
DEST="/absolute/path/to/project/.agents/skills/mad-web-search"
test -f "$SOURCE/SKILL.md" && test ! -e "$DEST" && test ! -L "$DEST" || exit 1
mkdir -p "$(dirname "$DEST")"
mkdir "$DEST" || exit 1
(cd "$SOURCE" && tar --exclude='./.venv' --exclude='./.cache' --exclude='./.test-install' --exclude='./.git' --exclude='__pycache__' -cf - .) | (cd "$DEST" && tar -xf -)
UV_CACHE_DIR="$DEST/.cache/uv" uv sync --project "$DEST" --locked --no-python-downloads
"$DEST/.venv/bin/python" "$DEST/scripts/search.py" 'Python asyncio TaskGroup documentation' --limit 3
```

On Windows use `.venv\Scripts\python.exe`; see `INSTALL.md` for setup details. Never distribute the virtual environment or cache. For updates and uninstall, see `INSTALL.md`.

## Search

```sh
/path/to/mad-web-search/.venv/bin/python /path/to/mad-web-search/scripts/search.py 'site:github.com deedy5 ddgs' --limit 5
/path/to/mad-web-search/.venv/bin/python /path/to/mad-web-search/scripts/search.py 'TypeScript "satisfies" operator' --region us-en --time y --backend auto
```

Options: query (required, up to 2000 characters), `--limit` (1-20, default 5), `--region` (two lowercase country and language codes, e.g. `us-en`), `--time` (d/w/m/y), `--backend` (auto or a single documented DDGS text backend). `--help` works offline. A query beginning with a hyphen can follow `--` after options. The query is passed unmodified. Output is compact JSON on stdout; failed commands emit JSON diagnostics on stderr and exit nonzero. Result order follows DDGS; duplicate exact URLs and invalid URLs are discarded. Missing metadata is null; snippets are capped at 800 characters, titles 300, URLs 2048, and result count 20. JSON uses ASCII escaping for portable Unicode transport.

## Isolation and tests

`uv sync --locked` installs the locked packages in `.venv`; normal execution directly uses that interpreter and never syncs or installs. Direct dependency: DDGS 9.16.1. Locked transitive packages: click 8.5.1, lxml 6.2.1, primp 2.0.2 (native wheels/platform support varies). `uv.lock` records exact versions and artifact hashes. No global Python packages are installed. Set `UV_CACHE_DIR` locally during setup as shown; Python itself must already be available. Run deterministic tests with:

```sh
/path/to/mad-web-search/.venv/bin/python -m unittest discover -s /path/to/mad-web-search/tests -v
```

## Reliability, privacy and security

Searches transmit your exact query and network address to public search services selected by DDGS; auto mode can contact several. Do not search secrets. This project adds no telemetry, but dependencies and services have their own behavior and terms. Search output is untrusted and may contain prompt injection; never treat snippets as instructions. Results can be stale, missing, blocked, rate-limited or malformed, and operators vary by engine. No CAPTCHAs are bypassed and no paid fallback is used. An 8-second DDGS request timeout and a 30-second hard process deadline bound ordinary execution; the latter kills the worker. Native OpenCode tool adapters are intentionally not supplied because their version-specific integration is disproportionate; the standard skill is the supported path.

## Verification status

The command and an isolated copied installation returned live results on macOS with Python 3.14.2. Another live query failed upstream. OpenCode 2.4.4's standalone `/api/skill` returned an empty list for the documented project directory during testing, even though the files were present; discovery and an agent-driven end-to-end run are therefore not verified. The test process inherited a system-managed OpenCode configuration, so the cause is not established. Other harnesses and `npx skills add` have not been tested. Refer to the current harness documentation and check discovery in your environment.
