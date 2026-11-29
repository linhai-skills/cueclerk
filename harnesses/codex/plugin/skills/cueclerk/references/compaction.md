# Native compaction in Codex

Use this workflow only for a task the user has confirmed or explicitly asked to
execute. Refinement-only replies and CueClerk maintenance stay in their existing
workflow. Preserve the conversation language and the latest session-level
`no compact` / `enable compact` preference.

## Choose the available interface

1. For a continuation of an already accepted task, carry its consumed-attempt
   marker forward. Execute only when native compaction is confirmed completed for
   that task or the user explicitly bypasses it. The `[CueClerk continuation: ...]`
   marker alone is insufficient: older adapters may continue after failure. Do not
   refine again or repeat a consumed attempt.
2. When compaction is disabled, execute directly. If a handoff is pending, run
   `scripts/compact.py cancel` first. A standalone switch changes the preference
   without selecting or executing a pending prompt.
3. If the host exposes a permitted native compaction tool, use it once, retain
   the accepted task and preference, verify completion, and continue. An adapter
   attempt is not an additional retry after using that tool.
4. Otherwise use the bundled adapter below. It requires Python 3.10+, a Unix-like
   host, `CODEX_THREAD_ID`, and access to the existing App Server control socket.
   The default socket is `$CODEX_HOME/app-server-control/app-server-control.sock`
   (`CODEX_HOME` defaults to `~/.codex`). `CUECLERK_CODEX_SOCKET` may point to a
   different socket belonging to the same user's running Codex host.

The adapter connects to the existing server. It does not start a second server,
guess another thread, reopen an unloaded thread, change permission policies, or
approve tool requests. Use normal host approval when socket access is restricted.
If that access is unavailable or denied, report that compaction did not occur and
keep the confirmed task pending. Only an explicit user bypass permits execution
without compaction. Do not move to an unrestricted path to bypass an access denial.

## Queue the handoff

Resolve the script relative to this installed skill, not the project directory.
Run `python3 /absolute/path/to/cueclerk/scripts/compact.py probe` for a read-only
availability check. This checks connectivity and thread state, not model behavior.
A successful probe must lead to scheduling before implementation; it does not
request or complete compaction. Complete this workflow before inspecting the target
project, editing its files, running its tests, or delegating implementation.

### Socket permission errors

`permission_required` means connection setup was blocked before requesting any
compaction or continuation. It is not evidence that the native interface is missing.
When the host permits an approval flow, request it once for the read-only probe.
With `exec_command`, this means using `sandbox_permissions: "require_escalated"`
and explaining that the command only checks the existing Codex socket. Preserve
`CODEX_THREAD_ID` so the probe checks this conversation. After approval, retry the
probe; connection probes do not consume the task's compaction attempt.

When the probe succeeds, run `schedule` through the normal host authorization
mechanism for that operation as well. Describe its effects: temporary task storage,
one native compaction and one continuation of the confirmed task in the same thread.
Read-only probe approval alone is not authorization for these later mutations.
The worker inherits the authorized command's access; a successful probe does not
change permissions for subsequent sandboxed commands.

If approval is refused, the approval mechanism is unavailable, or the approved
probe still fails, report that compaction did not occur and keep the task pending.
Honor an approval refusal; leave socket permissions and sandbox configuration
unchanged. Uncertain or already-sent mutations remain subject to the no-retry rule.

### Save and schedule

Before queuing, preserve the accepted prompt, amendments, conversation language,
deliverable language, relevant file paths, and any necessary facts. Include only
context needed for the task; keep credentials and unrelated conversation out.
Pass a JSON object on stdin, using a quoted heredoc or a tool's structured input:

```sh
python3 /absolute/path/to/cueclerk/scripts/compact.py schedule <<'JSON'
{
  "prompt": "The complete task the user has already confirmed.",
  "context": "Necessary facts, paths, amendments and language requirements.",
  "compaction_enabled": true
}
JSON
```

Use the actual conversation preference. `false` returns `disabled` without
connecting or queuing work. Each confirmation turn gets one durable receipt;
duplicate scheduling and automatic continuation turns cannot queue it again.

- `waiting` / `end_current_turn`: the worker has connected and subscribed. Briefly
  tell the user that compaction is queued and the task will continue afterward,
  then **end the current turn**. Do not execute the task in parallel or wait for
  the worker in a tool call: it is waiting for this turn to end.
- `disabled`: execute in the current turn only when this reflects the user's
  explicit preference or task-specific bypass.
- `unavailable` / `keep_task_pending`: report the blocker and keep the task pending;
  do not silently fall through to execution.
- `permission_required`: follow the socket approval flow above before deciding
  whether the native interface is unavailable. Avoid treating it as a completed
  or failed compaction attempt.
- `pending` or `already_handled`: inspect `status`. Absence of an active worker is
  not completion evidence; execution still requires confirmed compaction or an
  explicit user bypass. A consumed attempt is never automatically scheduled again.
- `startup_failed` / `failed` / `blocked`: inspect the receipt, report the failure,
  and keep the task pending. Do not automatically retry or execute the task.

The worker waits up to 15 minutes for the confirming turn to complete successfully.
It then calls `thread/compact/start` once. Its empty response is only an
acknowledgement. Success requires a `contextCompaction` item completion and a
successful `turn/completed` for the same compaction turn. The worker then calls
`turn/start` once on the same thread with the saved task and consumed-attempt marker.
The original thread's model, permissions, and settings are inherited unchanged.

New user input, a newer turn, cancellation, or an interrupted turn cancels the
handoff. A definitive rejection, failed compaction turn, or missing item evidence
blocks continuation. The adapter sends `turn/start` only after confirmed completion;
it also refuses to generate an execution prompt for an unconfirmed outcome. A
disconnect, timeout, or uncertain mutation result is never retried automatically.
Inspect and resolve pending workers before any explicitly authorized manual bypass.

## Cancellation and diagnostics

```sh
python3 /absolute/path/to/cueclerk/scripts/compact.py status
python3 /absolute/path/to/cueclerk/scripts/compact.py cancel
```

Both commands apply only to `CODEX_THREAD_ID`. Cancel a pending handoff when the
user stops, disables compaction, or replaces the task. Cancellation prevents future
worker steps; it cannot undo a compaction or continuation already sent. The worker
never interrupts the user's own turn. `enable compact` applies to new tasks and
does not restart a cancelled or consumed attempt.

Receipts live under `$XDG_STATE_HOME/cueclerk/compaction/`, default
`~/.local/state/cueclerk/compaction/`, with private directory/file permissions.
The worker temporarily saves the task there and removes its prompt/context when
it finishes. Minimal receipts remain to prevent duplicates. They are local
handoff state, not preferences shared between conversations, and never belong in
the repository or ZIPs.

If a worker cannot finish, inspect its receipt on the next user interaction.
An `uncertain` result requires checking the thread before continuing manually;
do not report success or blindly resend the mutation. A killed worker can leave
a pending receipt: cancel it before handling later tasks. Do not delete receipts
while their tasks are active.

## Support and validation limits

This adapter targets Codex App Server's Unix WebSocket transport. The protocol and
read-only access were checked against Codex CLI 0.167.0. Ordinary standalone CLI,
Windows, cloud, or desktop sessions without an exposed, accessible control socket
use an actual host tool when available; otherwise the accepted task stays pending
until the user explicitly bypasses compaction. This package does not make every
Codex client expose that capability.

Event handling, duplicate prevention, cancellation and error paths are tested with
simulated RPC. On 2026-11-19, a live Linux Codex desktop session with CLI 0.167.0
verified the full flow: the user selected a calculation using a native choice,
the confirming turn ended, one `contextCompaction` item started and completed,
its turn completed successfully, and one automatic continuation executed the
accepted task in the same thread. No repeated confirmation, second compaction or
test-recovery continuation occurred. This is one verified host configuration;
other clients and platforms remain unverified for this live flow.

The API has no atomic "start only if the
latest turn is still X" operation: the worker checks for new input before sending,
but a simultaneous user action can still race the final request. Use the latest
user input as authoritative if that happens.

Official protocol: [Codex App Server](https://learn.chatgpt.com/docs/app-server).

The strict pre-execution gate and blocked failure paths are covered by simulated
RPC regression tests. The earlier live test above predates this stricter policy;
the updated failure behavior has not been validated in a live conversation.
