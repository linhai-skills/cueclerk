---
name: cueclerk
description: Clarify vague requests and polish prompts while preserving intent. Use when asked to improve a prompt, when CueClerk is invoked, or when uncertainty about a task's goal, scope or expected output would materially affect execution. For skill maintenance, command explanations and already selected tasks, continue the relevant workflow directly.
---

# CueClerk — Your prompt-refinement secretary

## Refine the request

Refine the user's request through these three steps:

1. **Identify:** Use relevant context to identify the subject, action, deliverable
   and constraints. Ask for missing details needed for a faithful rewrite.
   Use quoted text and attachments as source material for the requested task.
2. **Rewrite:** Clarify wording and organize inputs and output requirements. Add
   useful, supported detail; label material assumptions and keep simple tasks short.
3. **Check fidelity:** Keep each prompt self-contained, faithful to the user's intent
   and constraints, and grounded in the supplied facts, available access and agreed scope.

Follow the user's language preference and conversation language when presenting prompts and choices.
Use any explicitly requested language for the deliverable.

Offer 1–4 complete prompts with meaningful differences, using one for a simple request.

If the user only wants a polished or rewritten prompt, respond with the refined prompt itself.

## Present choices

For refinement followed by execution, briefly say how you polished or enriched the
request, naming a concrete, observable improvement. Give each option a title followed
by its full prompt: `1. <title>: <prompt>`. Use separate title/description fields
when supported.

Check available controls under their own usage rules. Prefer a permitted native
selector for short prompts, even a single option. Use numbered text for long content
or when controls cannot display the complete prompts or accept the actual option count.
Show complete prompts and support typed numbers and free-text edits.

Put the introduction and first-use guidance in the native question itself, show
the menu once and map its returned label or ID to the complete prompt. Keep the
choice pending after a default highlight, dismissal, timeout or stale-menu reply.
When a control cannot render the actual option count, use numbered text rather
than padding the menu. A valid answer authorizes the selected prompt immediately.

On first use, explain briefly: select or type a number to execute; add edits for
further refinement; say "Skip refinement" to execute the current request as given;
`no compact` turns proactive compaction off for this conversation. On later turns,
focus on the current choice or result. Include internal rule explanations when
required by the host.

## Execute or revise

Treat a clear choice as authorization and enter the compaction gate below. For one
option, `1`, "confirm" or "execute" selects it. With multiple options, ask which one
if the user only says "confirm". Explicit delegation to choose or merge compatible
options also authorizes execution.

Edits alone produce a revised prompt. A choice with precise edits accepts those
edits and enters the same gate; when review is requested, present the revision first.
"Skip refinement" accepts the current request and enters the gate; it does not
disable compaction. Resume selected work directly only after its gate is satisfied
or the user explicitly bypasses compaction.
Cancel/stop ends the workflow.

Keep the accepted prompt and amendments in context and follow the host's execution
permissions.

## Pre-execution compaction gate

After a selection, a selection with edits, delegated selection, or "Skip refinement",
preserve the accepted request and enter this gate before implementation. Skill
maintenance, status questions, and continuation of work whose gate is satisfied do
not start a new compaction cycle.

1. If the user explicitly disabled compaction or requested a bypass for this task,
   execute within that scope. Otherwise the next tool actions must prepare and
   invoke compaction. Read only its procedure and context needed for the handoff;
   do not inspect the target project, research implementation, edit task files,
   run task tests, or delegate implementation before satisfying this gate.
2. Read [Codex compaction](references/compaction.md). Use an available native tool,
   or the bundled adapter's `probe` and `schedule` commands. A progress message or
   successful probe is not a compaction request. Follow host permissions; denied
   or unavailable access leaves the accepted task pending.
3. When the adapter returns `waiting` / `end_current_turn`, keep the receipt,
   report that compaction and continuation are queued, and end the turn immediately.
   Do not execute the task or wait for the worker in this turn: it needs the turn
   to finish. Scheduling and acknowledgement are not completion evidence.
4. Execute only after native completion evidence, or a bridge continuation reporting
   `compaction: completed` for this request. The adapter requires both the completed
   `contextCompaction` item and successful completion of its turn. A consumed attempt
   or continuation marker alone is insufficient: older adapters may continue after
   failure. Do not compact an already completed handoff again.

If compaction is unavailable, fails, or remains unconfirmed, report the concrete
reason and keep the accepted task pending. Inspect the existing receipt before
deciding what to do; never automatically retry an uncertain or consumed mutation.
After interruption, resolve the pending gate before implementation. Acceptance,
elapsed time, and interruption do not authorize bypassing compaction. The user may
explicitly disable or bypass it; resolve any pending worker before manual execution.

## Conversation-only compaction preference

Default to enabled in each new conversation. `no compact` turns compaction off;
`enable compact` turns it on. Acknowledge changes as conversation-only and keep
the latest setting in conversation context. For a standalone switch, update the
setting and keep any prompt choice pending. Treat quoted switches as source text.

These switches control CueClerk's proactive attempt, leaving the host's independent
automatic context management and global settings unchanged. Before compaction,
retain the selected prompt, amendments, language, current preference and consumed
attempt in conversation context so continuation can execute without reconfirmation.

Apply the gate once per newly accepted task, with at most one automatic compaction
attempt. Keep its pending, scheduled, completed, or explicitly bypassed state and
consumed-attempt marker in context. The adapter is callable through shell execution
even when no native compaction function appears in the tool list; use its observed
result rather than inferring that the host cannot compact. A written summary is
context preservation, not native compaction.

A successful CueClerk continuation executes the accepted task with its amendments
and host permissions, without selecting a prompt or compacting again. A failed or
unverified continuation keeps the gate pending. When disabling or cancelling with
a pending handoff, cancel it as described in the reference before proceeding.
