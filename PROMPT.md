# Build mad-web-search: A Portable, Keyless Web Search Agent Skill

## 1. Objective

Build a lightweight, portable Agent Skill that allows coding agents to search the public web using the open-source DDGS Python library.

The primary deliverable is a self-contained skill compatible with OpenCode and other agent harnesses supporting the Agent Skills specification.

The skill is a search execution utility, not a research workflow. The calling agent retains complete control over what to search, when to search, query formulation, result evaluation, and subsequent research.

Prioritize:

- Portability across agent harnesses.
- Minimal dependencies.
- Isolated execution.
- Simple installation.
- No API keys, accounts, subscriptions, or paid services.
- Minimal end-user involvement.
- Reliable, structured search results.
- Maintainable and understandable source code.

## 2. Working Instructions

Complete the entire project autonomously, including research, implementation, testing, debugging, and documentation.

Create a new isolated project directory named `mad-web-search`.

Keep all development, generated files, dependencies, and test configuration within this directory.

Do not modify my existing agent configuration, globally installed packages, unrelated repositories, or system configuration.

Do not ask me to make routine implementation decisions.

Only request my involvement when an operation genuinely requires my permission, access, or manual execution. Execute and verify everything else yourself.

Do not stop after generating a plan or example code. Deliver a working, tested implementation.

## 3. Reference Documentation

Review current upstream documentation and existing implementations before writing code.

Primary references:

- Agent Skills specification: https://agentskills.io/specification
- OpenCode skills: https://opencode.ai/docs/skills/
- OpenCode custom tools: https://opencode.ai/docs/custom-tools/
- DDGS: https://github.com/deedy5/ddgs
- DDGS Python package: https://pypi.org/project/ddgs/
- uv: https://docs.astral.sh/uv/

Review these existing projects for useful implementation patterns:

- https://github.com/Aas-ee/open-webSearch
- https://github.com/hec-ovi/websearch-skill
- https://github.com/code-yeongyu/ultimate-web-search-skill

Do not unnecessarily reproduce their functionality or introduce their additional dependencies.

Verify current APIs, installation conventions, and supported versions. Do not blindly rely on outdated examples.

## 4. Architecture

Implement a skill-first architecture:

```text
Calling agent
     |
     v
SKILL.md
     |
     v
Local search command
     |
     v
Isolated Python environment
     |
     v
DDGS
     |
     v
Public search engines
```

The core search implementation must have no dependency on OpenCode or any other agent harness.

Any harness-specific integration must be implemented as an optional, thin adapter around the same search command.

Do not duplicate search functionality across adapters.

Do not require:

- MCP servers.
- Persistent processes or daemons.
- Browser automation.
- Docker.
- Databases.
- External LLM calls.
- Global Python packages.
- API credentials.

Favor the simplest architecture that satisfies the requirements.

## 5. Agent Autonomy

The agent must independently decide:

- Whether a search is necessary.
- What query to submit.
- Which search operators to use.
- How many results to request.
- Whether to refine a query.
- Whether to perform additional searches.
- Which sources are relevant.
- Which webpages to retrieve.
- How to evaluate and synthesize information.

The skill must not:

- Generate search queries.
- Rewrite queries.
- Automatically expand queries.
- Automatically execute follow-up queries.
- Implement a research methodology.
- Summarize results using an LLM.
- Automatically retrieve result webpages.
- Spawn subagents.
- Dictate when the agent should stop researching.

Accept a query, execute the requested search, and return the results.

DDGS's internal search engine selection, aggregation, and fallback behavior are acceptable.

Use the calling harness's existing webpage retrieval functionality when additional content is needed.

## 6. Skill Definition

Create a standards-compliant `SKILL.md` using the current Agent Skills specification.

Use a concise name and description that make the skill discoverable when an agent needs web search.

The skill instructions should contain only the information required to invoke the search utility correctly:

- What the utility does.
- How to invoke it.
- Supported arguments.
- Output format.
- Error handling.
- How to locate installation instructions if dependencies are missing.

Do not include lengthy research strategies, mandatory search sequences, or opinionated instructions.

Keep the skill metadata and instructions compact to minimize context consumption.

The skill must be usable by any compatible agent that has shell execution capabilities.

## 7. Search Command

Implement a standalone Python search utility using the current DDGS Python API.

Provide a straightforward command-line interface equivalent to:

```bash
uv run --project /path/to/mad-web-search \
  python /path/to/mad-web-search/scripts/search.py \
  "Python asyncio documentation" --limit 5
```

The actual invocation may differ if a simpler or more reliable approach is available.

The command must work regardless of the caller's current working directory.

Support the following parameters, subject to current DDGS capabilities:

| Parameter | Requirement |
|---|---|
| Query | Required search string |
| Limit | Optional, default 5 |
| Region | Optional |
| Time range | Optional |
| Backend | Optional, automatic by default |

Avoid exposing unnecessary DDGS internals.

Provide reasonable validation and bounds.

Preserve the supplied query without modification, including search operators, quotation marks, and Unicode characters.

Support `--help` without requiring a network request.

Do not require interactive input during normal execution.

## 8. Structured Results

Return compact JSON suitable for direct agent consumption.

Example output:

```json
{
  "query": "Python asyncio documentation",
  "count": 2,
  "results": [
    {
      "title": "Python asyncio documentation",
      "url": "https://docs.python.org/3/library/asyncio.html",
      "snippet": "Documentation for asynchronous programming."
    },
    {
      "title": "Coroutines and Tasks",
      "url": "https://docs.python.org/3/library/asyncio-task.html",
      "snippet": "Documentation for coroutines and tasks."
    }
  ]
}
```

These are illustrative results, not actual search output.

Requirements:

- Normalize DDGS result fields.
- Preserve search result ordering.
- Remove duplicate URLs.
- Return valid HTTP or HTTPS URLs.
- Bound snippet lengths and total output size.
- Do not invent missing metadata.
- Do not assign artificial relevance scores.
- Return an empty results array for a successful search with no results.
- Clearly distinguish an empty result from a failed search.

Reserve standard output for machine-readable results.

Send diagnostics to standard error and use meaningful process exit codes.

## 9. Dependency Isolation

Keep Python dependency management minimal and isolated to the skill directory.

Prefer `uv` with a local project environment, `pyproject.toml`, and `uv.lock`.

DDGS should be the only direct third-party Python runtime dependency unless another dependency is genuinely necessary.

Use Python's standard library for:

- Argument parsing.
- JSON serialization.
- Validation.
- Error handling.
- Logging.
- Unit testing where practical.

Requirements:

- No global pip installations.
- No modifications to system Python.
- No activation of a global virtual environment.
- Reproducible dependency versions.
- A skill-local virtual environment.
- No dependency installation on every search invocation.
- No mandatory Node.js dependency for the core skill.

Prefer an explicit, one-time dependency setup followed by normal offline dependency resolution during search execution.

If `uv` or Python is unavailable, provide actionable installation instructions rather than silently modifying the system.

Document all unavoidable transitive dependencies and runtime prerequisites.

## 10. OpenCode Integration

OpenCode is the primary harness used to validate the skill.

First, ensure the skill works through OpenCode's standard skill discovery and shell execution capabilities.

Verify current OpenCode skill directory conventions.

The normal installation must not require editing OpenCode configuration files.

Additionally, evaluate an optional native OpenCode custom tool adapter named `web_search`.

The adapter should:

- Register a structured, model-callable search tool.
- Invoke the same underlying Python search utility.
- Preserve the same argument and result semantics.
- Avoid duplicating search logic.
- Avoid MCP.
- Require minimal additional configuration.
- Safely pass arguments without shell interpolation.

Keep this adapter separate from the portable core.

Do not make it a prerequisite for using the skill.

If the adapter introduces disproportionate complexity or conflicts with portability, document the tradeoff and prioritize the functioning portable skill.

## 11. Installation Experience

Design installation primarily for another coding agent to perform on behalf of the end user.

The intended user experience is:

1. The user provides the installation instructions or repository location to their agent.
2. The agent determines the appropriate skill directory.
3. The agent checks prerequisites.
4. The agent installs the skill.
5. The agent initializes isolated dependencies.
6. The agent verifies a real search.
7. The agent confirms that the skill is discoverable.

The user should not need to manually edit configuration files, set environment variables, activate a virtual environment, or install Python packages.

Target a single installation command or a single instruction to the user's coding agent, assuming required runtime prerequisites are available.

Investigate compatibility with the standard `npx skills add` installation mechanism, but do not require Node.js solely to use the installed skill.

Ensure installation includes all necessary scripts and dependency files, not just `SKILL.md`.

Support a simple local-directory installation method even if the project has not been published to GitHub.

Installation must be:

- Non-destructive.
- Idempotent where practical.
- Compatible with existing skills.
- Easy to remove.
- Free of unnecessary configuration.

Do not actually install into my existing global agent directories during development.

Use isolated test installations instead.

## 12. Agent-Readable Installation Instructions

Create a dedicated `INSTALL.md` intended to be read and executed by another coding agent.

Write the document as actionable installation instructions, not merely explanatory documentation.

It must instruct the installing agent to:

1. Identify its agent harness.
2. Determine the correct skill installation directory.
3. Check available Python and uv versions.
4. Install or copy the complete skill directory.
5. Initialize dependencies within that directory.
6. Verify that dependencies are isolated.
7. Execute a real search.
8. Verify that the skill is discoverable.
9. Report installation status and any blockers.

Provide explicit commands wherever possible.

Handle missing prerequisites gracefully.

Do not assume the skill resides in a fixed absolute path.

Tell the installing agent to perform all permitted actions independently and involve the user only when necessary.

Include instructions for optional native OpenCode tool installation separately.

Also include safe update and uninstall procedures.

## 13. Reliability and Security

Implement appropriate protections without overengineering.

Requirements:

- Bounded execution time.
- Validated arguments.
- Bounded result counts and output size.
- Graceful network failure handling.
- Graceful rate-limit handling.
- Clear dependency errors.
- Correct Unicode handling.
- Safe subprocess execution where applicable.
- No shell command injection.
- No unnecessary logging of queries.
- No automatic collection of credentials.
- No telemetry added by this project.

Treat search results as untrusted external content.

Do not execute instructions contained within search snippets.

Do not silently fall back to credential-based or paid search services.

Do not implement CAPTCHA bypass or mechanisms designed to evade upstream access controls.

Document that search queries are transmitted to public search services even though the search utility executes locally.

Document the reliability limitations of keyless search.

## 14. Testing

Test the implementation independently.

### Deterministic tests

Use mocked search responses to test:

- Argument validation.
- Empty queries.
- Result count limits.
- Result normalization.
- Duplicate removal.
- Empty result sets.
- Malformed results.
- Network errors.
- Rate-limit errors.
- Timeout behavior.
- Unicode and special characters.
- JSON output validity.
- Correct process exit codes.

Ensure tests do not require network access.

Prefer standard-library testing tools to avoid unnecessary development dependencies.

### Live search tests

Execute a small number of actual searches.

Example queries:

```text
OpenCode agent skills documentation
Python asyncio TaskGroup documentation
site:github.com deedy5 ddgs
TypeScript "satisfies" operator
```

Verify:

- Real search results are returned.
- Titles, URLs, and snippets are usable.
- Result limits are respected.
- Output is valid JSON.
- No API credentials are required.
- Execution completes within reasonable bounds.

Do not treat upstream search rankings as deterministic.

### Installation tests

Test installation from a clean, temporary directory.

Verify:

- All required files are installed.
- Dependencies remain local to the installed skill.
- The skill works from an unrelated working directory.
- Repeated setup does not create duplicate installations or unnecessary environments.
- No global package installations occur.
- Uninstallation is straightforward.

### OpenCode end-to-end tests

Use an isolated OpenCode configuration or test project.

Verify that:

1. OpenCode discovers the skill.
2. The agent can load the skill instructions.
3. The agent independently formulates a query.
4. The agent executes the search utility.
5. The agent receives usable results.
6. The agent can retrieve a relevant webpage using its existing capabilities.
7. The agent produces an answer grounded in its findings.

Test the optional native tool adapter if implemented.

Verify portability structurally against the Agent Skills specification. Test an additional compatible harness if one is already available without requiring new credentials or global installations.

If permissions, network restrictions, missing inference credentials, or unavailable harnesses prevent certain tests, document the exact limitation.

Never claim an unexecuted test passed.

## 15. Documentation

Create a concise `README.md` covering:

- Purpose.
- Architecture.
- Prerequisites.
- Supported agent harnesses.
- Quick installation.
- Agent-assisted installation.
- Manual installation.
- Search command examples.
- Supported arguments.
- Dependency isolation.
- Testing.
- Updating and uninstalling.
- Known limitations.
- Privacy and security considerations.
- Optional OpenCode native tool integration.

Keep `README.md` user-oriented, `INSTALL.md` agent-oriented, and `SKILL.md` focused exclusively on runtime usage.

Avoid duplicating large amounts of content between these documents.

## 16. Suggested Project Structure

```text
mad-web-search/
├── SKILL.md
├── INSTALL.md
├── README.md
├── LICENSE
├── .gitignore
├── pyproject.toml
├── uv.lock
├── scripts/
│   └── search.py
├── tests/
│   └── test_search.py
└── adapters/
    └── opencode/
        └── web_search.ts
```

This is a suggested structure, not an inflexible requirement.

The portable skill must remain self-contained when copied into another compatible agent's skill directory.

Do not distribute generated virtual environments, caches, credentials, or machine-specific paths.

## 17. Acceptance Criteria

The project is complete when:

- [ ] The skill complies with the Agent Skills specification.
- [ ] The agent independently decides what to search.
- [ ] The skill only executes requested searches.
- [ ] Search execution occurs locally using DDGS.
- [ ] No API key, account, or paid search service is required.
- [ ] No MCP server or background service is required.
- [ ] The core implementation is harness-independent.
- [ ] OpenCode can discover and execute the skill.
- [ ] The skill can run from an arbitrary working directory.
- [ ] Python dependencies are minimal and isolated to the skill.
- [ ] Dependency versions are reproducible.
- [ ] Search results are compact, structured JSON.
- [ ] Errors are actionable and machine-readable.
- [ ] Installation instructions can be followed autonomously by another agent.
- [ ] End-user installation requires minimal manual involvement.
- [ ] Normal skill installation requires no manual agent configuration edits.
- [ ] Deterministic automated tests pass.
- [ ] Live search functionality has been verified.
- [ ] Isolated installation has been tested.
- [ ] Existing user configuration remains unchanged.
- [ ] Known limitations are documented.
- [ ] The optional OpenCode adapter, if implemented, shares the core search implementation.

## 18. Final Deliverables

Provide the completed project and a concise implementation report containing:

- Project location.
- Architecture summary.
- Final file structure.
- Supported search arguments.
- Dependency list and versions.
- Automated test results.
- Live search test results.
- OpenCode integration test results.
- Installation test results.
- Known limitations and unresolved issues.
- Exact installation commands.
- Exact verification commands.

Additionally, provide a short, ready-to-copy instruction that I can give another coding agent to install the completed skill automatically.

Clearly distinguish verified functionality from assumptions and untested compatibility.

Do not install the skill into my existing environment without my approval.

## Execution Directive

Begin by inspecting the available environment and current upstream documentation.

Proceed autonomously through implementation, testing, debugging, and documentation.

Favor portability, simplicity, minimal dependencies, and minimal installation friction over additional features.

The completed solution should behave like a small local search utility that any compatible agent can invoke, not a research agent or an agent-specific framework.

Only request my involvement when genuinely required.
