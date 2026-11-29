# CueClerk

Your prompt-refinement secretary. **v1.0.1**

CueClerk clarifies vague requests and polishes prompts while preserving your intent. Get the rewritten prompt directly, or choose from **1–4 useful options**
and continue with the selected task without repeating prompt selection, subject to
the host's permission requirements. Each option
has a title and full prompt. Native choices are used when available; long prompts
use text.

An assistant may also use CueClerk when uncertainty about the goal, scope or expected
output would materially affect execution. It helps you confirm the intended task
before proceeding. A short but clear request does not need this extra step.

## Install

Download your platform's ZIP from the [latest release](https://github.com/linhai-skills/cueclerk/releases/latest).
Downloads are public; no GitHub account or repository access is required.
No GitHub CLI is required. Extract to a permanent folder before installing a local plugin.

| Platform | Download | Install |
| --- | --- | --- |
| Codex | `cueclerk-codex-1.0.1.zip` | Extract, then run the Codex commands below. |
| Claude Code | `cueclerk-claude-code-1.0.1.zip` | Extract, then run the Claude commands below. |
| DeepSeek Harness | `cueclerk-deepseek-harness-1.0.1.zip` | Extract `cueclerk` into `~/.dsh/skills/` (or `$DSH_HOME/skills/`). |
| WorkBuddy | `cueclerk-workbuddy-1.0.1.zip` | Open **Skills → Add Skill → Upload Skill** and select the ZIP. |

**Validation scope:** checks cover skill format, packages, local Codex installation
and simulated compaction/continuation events. A live test on a Linux Codex desktop
host with CLI 0.167.0 verified native selection, one completed native compaction
and automatic execution in the same thread, without repeated confirmation or
compaction. Other clients and platforms have not had this live flow verified.
Native selection controls depend on the host.

| Platform | Native choices | CueClerk-triggered compaction |
| --- | --- | --- |
| Codex | Host question control when available | Bundled socket adapter on compatible hosts; live flow verified on one Linux host. |
| Claude Code | `AskUserQuestion` when its schema fits | No bundled adapter; `/compact` cannot be invoked through `Skill`. |
| DeepSeek Harness | Exposed `ask_user_question`; pending replies remain open | Native host service exists, but this skill bundle adds no callable adapter. |
| WorkBuddy | Exposed question control, otherwise text | No bundled adapter; a callable API was not established by the reviewed public docs. |

For the last three, CueClerk uses a permitted native operation if the current host
exposes one; otherwise it explains the observed limit and executes without proactive
compaction. Their integration rules were checked against documentation/source, not
live authenticated conversations. Each platform's install guide explains updates
and verification. These are capability limits, not claims that the host cannot compact.

**Codex automatic compaction:** the Codex package includes an adapter for an existing
App Server Unix control socket. It needs Python 3.10+ on the Codex host and permission
to access that socket. After selection, the Codex skill requires confirmed
compaction before project inspection or implementation. Clients without this
interface may use an exposed native compaction tool; otherwise the task stays
pending until the user explicitly bypasses compaction. See the
[Codex guide](harnesses/codex/INSTALL.md). Sandbox socket restrictions use the host's
normal approval flow; denied or unavailable approval does not silently permit
execution. The adapter blocks automatic continuation after rejection, a failed
compaction turn, or missing completion evidence. These strict failure paths have
simulated regression coverage; the earlier live test predates this policy.

**Codex** — replace the path with your extracted folder:

```sh
codex plugin marketplace add /path/to/cueclerk-codex
codex plugin add cueclerk@cueclerk-codex
```

**Claude Code** — run in your terminal:

```sh
claude plugin marketplace add /path/to/cueclerk-claude-code
claude plugin install cueclerk@cueclerk-claude
```

Start a new session. In Claude Code, use `/cueclerk:cueclerk <request>`.
In Codex, select the CueClerk plugin/skill; in DeepSeek Harness or WorkBuddy, ask
"Use CueClerk to refine this request: ...". `~` means your user home directory.
Prompt refinement itself requires no Python. Only the Codex compaction adapter uses it.

**Skill-only alternative:** for Codex, copy the complete `plugin/skills/cueclerk`
folder from `cueclerk-codex-1.0.1.zip` plus `plugin/LICENSE` into
`~/.agents/skills/cueclerk`, then invoke `$cueclerk`. This includes the compaction
adapter. For Claude Code, copy the same `plugin/skills/cueclerk` folder and license
from the Claude Code ZIP into `~/.claude/skills/cueclerk`, then invoke `/cueclerk`.
The portable `cueclerk-1.0.1.zip` provides generic rules, without platform integration
sections or the Codex socket adapter.
Install on each host where you run Codex; updating one machine does not update
another SSH host. Existing `~/.codex/skills/cueclerk` installs can be upgraded
in place using the same complete Codex skill folder.
Use either the plugin or standalone skill to avoid duplicate entries. Back up the
old skill outside discovery directories before replacing it.

## Ask an AI to install

Give your assistant [INSTALL.md](INSTALL.md) and say:
"Install CueClerk for Claude Code using these instructions."
It will use the matching platform guide and report what was actually installed.

## Platform folders

| Folder | Package |
| --- | --- |
| [harnesses/codex](harnesses/codex/INSTALL.md) | Codex plugin manifest, local marketplace and bundled skill |
| [harnesses/claude-code](harnesses/claude-code/INSTALL.md) | Claude plugin manifest, local marketplace and bundled skill |
| [harnesses/deepseek-harness](harnesses/deepseek-harness/INSTALL.md) | Filesystem skill bundle |
| [harnesses/workbuddy](harnesses/workbuddy/INSTALL.md) | Uploadable skill bundle |

The last two use documented skill loading, not an invented plugin manifest.
Platform-neutral rules live in `skills/cueclerk`. Each platform preserves that
workflow and adds its own integration rules; Codex also includes a compaction
reference and Python adapter. Preserve those sections when merging shared edits.
The root license is added
to each release package.

## Use and preferences

Choose an option, type its number, or add edits. Say "Skip refinement"
to execute your current request as given. `no compact` disables compaction for the current conversation;
`enable compact` re-enables it. New conversations default to enabled. A switch alone
does not choose a prompt. `cancel` stops the workflow.
These switches affect CueClerk's proactive attempt, not the host's automatic context
management or global settings.
Each confirmed task gets at most one automatic compaction attempt. Codex can queue
compaction after the confirming turn ends and continue the task in the same thread.
The continuation skips further compaction and prompt confirmation. Other platforms
use their own callable native interfaces. The portable and other platform skills
report missing compaction and continue. The Codex package instead keeps the task
pending unless compaction completes or the user explicitly bypasses it; a written
summary is not compaction.

Preferences stay in the conversation only. The Codex adapter temporarily saves the
confirmed task outside the plugin and keeps a small receipt to prevent duplicates.
See [SKILL.md](skills/cueclerk/SKILL.md) for the shared workflow and
[Codex compaction](harnesses/codex/plugin/skills/cueclerk/references/compaction.md)
for requirements, cancellation and failure handling.

## Build release packages

Run `python3 -m unittest discover -s tests -v`, then
`python3 scripts/package_release.py`. The five platform ZIPs and `SHA256SUMS`
are written to `dist/`; runtime state, caches, and tests are excluded.
Update `VERSION`, plugin manifests, versioned download names, and
`releases/<version>.md` together. A push changing `VERSION` on `main` runs the
release workflow, validates the packages, uploads all assets to a draft release,
and publishes it. Existing releases are never overwritten automatically.

[MIT license](LICENSE).
