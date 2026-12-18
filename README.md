# DiffProof

**Don't just trust AI-generated code. Verify it.**

DiffProof is a portable Agent Skill for evidence-based code change verification. It combines a local, read-only Git inventory script with instructions for reviewing diffs, selecting relevant tests, and reporting what was actually verified. It is designed for Codex and Claude Code; integration behavior has not yet been evaluated in live agent sessions.

## Why use it?

- Inventory staged, unstaged and untracked files, including renames and deletions.
- Flag filenames associated with authentication, data migrations, dependencies, CI and configuration.
- Separate passing, failing, blocked and unexecuted checks, and show which version each check covered.
- No third-party Python dependencies, API keys, or network access required by the scanner.

## Install

Requirements: Git and Python 3.9+. With Node.js available, the documented skills CLI installation syntax is:

```sh
npx skills add teseong2003-web/diffproof --skill diffproof
```

Live CLI installation has not yet been verified. Alternatively, from a local clone of this repository, copy the whole skill directory into your target project:

```sh
# Codex (run from the DiffProof checkout)
mkdir -p /path/to/project/.agents/skills
cp -R skills/diffproof /path/to/project/.agents/skills/

# Claude Code
mkdir -p /path/to/project/.claude/skills
cp -R skills/diffproof /path/to/project/.claude/skills/
```

Replace `/path/to/project` with your actual project directory. On Windows, copy the folder using Explorer or PowerShell. Start a new agent session in the target project and ask:

> Use the diffproof skill to verify my current changes. Report actual checks separately from unexecuted checks.

Run the scanner without an agent:

```sh
python3 skills/diffproof/scripts/scan.py --repo /path/to/project
```

## Example

An edit to `src/auth.py` and `tests/test_auth.py` produces a JSON inventory with security/test tags and suggested checks. The agent must inspect the actual changes and run authorized tests before reporting a pass. The scanner always marks verification as `not_run`.

### When the tested code is not the code being committed

Suppose you stage a change, then make an opposite edit in the working tree. `git diff HEAD` can be empty even though the staged version differs. DiffProof's scanner still reports both changes (`MM`). If the working-tree version passes a test, report that pass for the working tree only. If the staged snapshot wasn't tested, report it as `NOT RUN`, rather than copying the working-tree result.

## Scope and limitations

The scanner examines Git status for the index and working tree, not already committed branch differences. The agent instructions describe how to review a requested committed range separately. File tags are heuristic, not vulnerability findings. Ignored files are excluded; inspect submodules separately. The scanner does not run project code, read file contents, or send data to a server. Output contains changed filenames, which may themselves be sensitive. Agent execution is governed by the agent's environment and permissions. Review unfamiliar repositories and test commands before running them.

## Development

```sh
python3 -m unittest discover -s tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Released under the MIT License.
