# Codex

Download the platform ZIP from the [latest release](https://github.com/linhai-skills/cueclerk/releases/latest).

This folder is a local plugin marketplace. The plugin is in `plugin/`, with a
`.codex-plugin/plugin.json` manifest and the bundled `skills/cueclerk` skill.

From a source checkout, replace `/path/to/cueclerk-codex` below with the absolute
path to `harnesses/codex`. For the release ZIP, use its extracted folder. Keep it
at a permanent location.

```sh
codex plugin marketplace add /path/to/cueclerk-codex
codex plugin add cueclerk@cueclerk-codex
codex plugin list --marketplace cueclerk-codex --json
```

Start a new session and select CueClerk. If this client has no plugin support,
copy `plugin/skills/cueclerk` plus the license to `~/.agents/skills/cueclerk`
(or `<project>/.agents/skills/cueclerk`) and use `$cueclerk`.
Copy the entire skill folder, including `references/compaction.md`,
`scripts/compact.py` and `scripts/codex_rpc.py`. Avoid keeping a standalone copy
active alongside the plugin.

For automatic compaction, use `cueclerk-codex-1.0.1.zip` for both plugin and
standalone installs. The portable `cueclerk-1.0.1.zip` contains no socket adapter.
Install on the host running the conversation: updating one machine leaves other
SSH hosts unchanged. When upgrading an existing `~/.codex/skills/cueclerk` install,
back it up outside skill-discovery directories and replace that complete folder
with `plugin/skills/cueclerk` plus the license, keeping only one active copy.
Reload the installed SKILL.md and its compaction reference in an existing
conversation; start a new session if the client still uses the previous skill.

## Automatic compaction

The adapter uses Python 3.10+ and the existing Codex App Server Unix control socket.
After task confirmation, it saves necessary context, waits for the current turn to
end, requests native compaction, verifies completion, and continues in the same
thread. Each task consumes at most one attempt. Session-level `no compact` and
`enable compact` remain available.

The default socket is under `$CODEX_HOME/app-server-control/` (usually `~/.codex/`).
It must belong to the running host and be accessible under normal host permissions.
When a sandbox blocks the socket, CueClerk requests normal host approval for the
probe and, if available, the handoff operation. A successful read-only probe does
not grant access to later sandboxed commands. Denied approval is respected.
No server or runtime is installed automatically. Selection enters a pre-execution
gate: project inspection and implementation wait until compaction is confirmed.
If the interface is unavailable, denied, or fails, CueClerk reports the reason and
keeps the task pending. Only an explicit user bypass (including `no compact`)
permits execution without compaction. A generated summary or successful probe is
not treated as native compaction.

Simulated protocol checks pass. A live test on a Linux Codex desktop host with
CLI 0.167.0 verified native task selection, one completed native compaction and
automatic execution in the same thread, without repeated confirmation or compaction.
This verifies that host configuration, not every Codex client or platform.
That live test predates the strict gate; its blocked failure paths have simulated
regression coverage, not a new live-conversation validation.
See [compaction requirements and diagnostics](plugin/skills/cueclerk/references/compaction.md).

Reference: [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins).
