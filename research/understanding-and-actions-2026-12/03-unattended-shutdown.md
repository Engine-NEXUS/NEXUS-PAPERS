# 03. Unattended shutdown

## 1. Why it is special

Nobody is there to see what goes wrong. The two errors are not equal:

| Error | Harm |
|---|---|
| Does not shut down | electricity, annoyance, lost trust |
| Shuts down too early | lost work, an agent stopped in the middle, a broken repository |

The present design avoids the second error so strongly that the first has become normal, and it does not tell the owner clearly.

## 2. What must be true

Eight conditions stand in a row (sentence, permission, mode, hook, end, settle time, countdown, apps closed). If each one alone is met in 95 %
of cases and they are independent, all are met in 0.95⁸ ≈ 66 % **[H, illustration only]**. A long row of careful checks makes an unreliable
feature, unless failures are found when the plan is **made**.

## 3. When has an agent finished?

| Agent | End of a turn | What else | Limits |
|---|---|---|---|
| Claude Code | `Stop`; `StopFailure` for an API error; `Interrupt` | `Notification` with `permission_prompt` or `idle_prompt`; `SessionEnd` | **[D]** ([hooks](https://code.claude.com/docs/en/hooks.md)); read in part |
| Codex | `Stop` | `PermissionRequest`; `SessionEnd`, also after 30 minutes without a client | a new or changed hook must be approved with `/hooks` **[D]** ([hooks](https://learn.chatgpt.com/docs/hooks.md)) |
| Antigravity | `Stop` with `terminationReason` and `fullyIdle` | no event for a waiting permission | project hooks blocked until the folder is trusted **[D]** ([hooks](https://antigravity.google/docs/hooks.md)) |

- `fullyIdle` is the best signal of the three: it is true only when background work is over. "Stop" without it is not the end.
- A turn that ends is not a task that is complete. The agent may have asked a question in its last sentence. NEXUS reads the last message for
  this reason (`session_verdict.rs`).
- One user reports that Stop hooks in a project's `.agents/hooks.json` never ran in the Antigravity IDE 1.107.0 on Windows **[O]**
  ([forum](https://discuss.ai.google.dev/t/stop-and-posttooluse-hooks-in-agents-hooks-json-never-fire-antigravity-ide-1-107-0-windows/178288)). NEXUS uses the
  global file `~/.gemini/config/hooks.json` **[C]**, which is a different place. To be tested in the IDE and in the command line version.

A finish must come from a hook that has reported **at least once before** on this computer. An installed hook that has never
reported is a guess.

## 4. Shutting Windows down

From Microsoft's documentation, read in search extracts **[S]**:

- With a waiting time above zero, `shutdown` **forces** apps to close: "if the timeout period is greater than 0, the /f parameter is implied"
  ([shutdown](https://learn.microsoft.com/windows-server/administration/windows-commands/shutdown)). So a countdown must be NEXUS's own and the
  command must use `/t 0`, as it does today **[C]**.
- Apps can ask for a delay with a reason that is shown to the person
  ([ShutdownBlockReasonCreate](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-shutdownblockreasoncreate)); they should not rely on it.
- Without force, a program with unsaved work can stop the shutdown even after the command was accepted
  ([system shutdown functions](https://learn.microsoft.com/en-us/windows/win32/shutdown/system-shutdown-functions)).

So "the command returned without an error" is not "the computer is off". A process cannot see its own computer being off, but it can see
that it is **still running** two minutes later. That is the check to add: still here → write down which windows are open, and say it at the
next start.

## 5. The terminal question

NEXUS sends every window a polite close request and waits 8 seconds **[C]**. A terminal with several tabs or a running program may answer
with a question **[H]**. The agent whose end started all this lives in exactly such a window. Test before building:

| Window | One tab, idle | Three tabs | Agent idle in the tab |
|---|---|---|---|
| Windows Terminal | ? | ? | ? |
| PowerShell window | ? | ? | ? |
| VS Code terminal | ? | ? | ? |

## 6. Permission

A permanent switch that is off by default protects people who never use the feature. Someone who has just said "shut down when Claude has
finished" has expressed a wish; a switch in a menu adds no knowledge. A question that names the act and the moment does:

> "Unattended shutdown is off. Shall I shut down this once when Claude finishes, sir?"

Properties of the permission: for one plan, for one kind of action, ends with the plan, a restart or the time limit, is never passed to another
agent, and is never given by text on the screen or by an agent's answer. The last point matters because agents' messages are read by NEXUS.
