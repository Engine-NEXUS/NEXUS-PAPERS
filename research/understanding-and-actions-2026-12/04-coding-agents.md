# 04. Starting and following coding agents

State: 2026-12-23. These programs change every week. Test on the installed version and write the version down.

## 1. Ways to start

### Claude Code

| Way | Command | Notes |
|---|---|---|
| Visible, with a task | `claude "task"` | "Start interactive session with initial prompt". That the text is sent at once is not stated in words **[D]** ([CLI](https://code.claude.com/docs/en/cli-reference.md)) |
| Background | `claude -p "task"` | text, json or stream-json. `stream-json` needs `--verbose` **[D]** ([headless](https://code.claude.com/docs/en/headless.md)) |
| Go on | `claude -c`, `claude -r <id> "task"` | **[D]** |
| Link | `claude-cli://open?q=...&cwd=...` | at most 5,000 characters; `cwd` absolute, no network paths; also `repo`. **Waits for Enter** and shows a warning. Registered only after a first message in an interactive session. On Windows prefers Windows Terminal, then PowerShell, then cmd **[D]** ([links](https://code.claude.com/docs/en/deep-links.md)) |

- Since 2.1.302, `-p` starts in manual mode when nothing sets a mode. What needs approval is then **denied** **[D]**.
- `--permission-mode acceptEdits` allows file changes and simple file commands. `--allowedTools` allows single tools **[D]**.
- In the background, a project's hooks and MCP servers start even in a folder that was never trusted, unless `--bare` is given **[D]**. NEXUS
  chooses the folder, so NEXUS carries the risk: background start only in folders the owner has used before.
- When checking a result, read `is_error`; an API error can carry `subtype: "success"` **[D]**.

### Codex

| Way | Command | Notes |
|---|---|---|
| Visible | `codex "task"` | "Optional text instruction to start the session". Sent or only filled in: **not stated** **[S]** ([commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli)) |
| Background | `codex exec "task"` | read-only by default; `--sandbox workspace-write` for changes; `--json` for events; `--full-auto` is gone **[D]** ([non-interactive](https://learn.chatgpt.com/docs/non-interactive-mode.md)) |
| Go on | `codex exec resume --last "task"` | **[D]** |
| Link | `codex://new?prompt=...&path=...` | desktop app. Fills in the text, does **not** send it **[D]** ([commands](https://learn.chatgpt.com/docs/reference/commands.md)) |

- `exec` wants a git repository, or `--skip-git-repo-check` **[D]**.
- One report says that MCP calls are cancelled in `exec` when the input is closed **[O]** ([issue 24135](https://github.com/openai/codex/issues/24135)).

### Antigravity

| Way | Command | Notes |
|---|---|---|
| Visible | `agy -i "task"` | "Run an initial prompt interactively and continue the session" **[D]** ([reference](https://antigravity.google/docs/cli/reference)) |
| Background | `agy -p "task"` | text, json, stream-json; needs one earlier sign-in in a terminal **[D]** ([headless](https://antigravity.google/docs/cli/headless.md)) |
| Go on | `agy -p "task" -c`, `--conversation <id>` | **[D]** |
| Link | none found | |

- Since 1.5.7, `-p` uses the automatic mode where available: changes in the project happen without asking. What cannot be approved is left out,
  and the program still ends with 0 **[D]**. Exit code 0 is therefore not success.
- Some builds printed nothing when their output was not a terminal **[O]** ([issue 76](https://github.com/google-antigravity/antigravity-cli/issues/76)).
- There is a public question whether calling `agy --print` from other programs is allowed **[O]**
  ([forum](https://discuss.ai.google.dev/t/is-invoking-the-official-antigravity-cli-agy-print-from-a-third-party-developer-tool-an-acceptable-use/175462)). We have not
  read an official answer. A visible window that the owner uses is the cautious choice until then.

NEXUS's code says that Antigravity cannot take a task. With `agy -i` that is no longer so.

## 2. Comparison of designs

| | Visible terminal | Hidden helper | Link |
|---|---|---|---|
| Starts by itself | yes, to be confirmed for Codex | yes | **no** |
| The owner sees the work | yes | no | yes |
| Questions of the agent | answered in place | need a way through NEXUS | in place |
| Works for all three | yes | not Antigravity | not Antigravity |
| Extra software | none | Node.js, about 68 MB | none |
| Knows the end | hook | hook and output | hook |

Recommendation: visible terminal, with hooks for the end. The helper stays for "in the background".

Pressing Enter for the owner after a link was considered and rejected: both makers wait on purpose, and a key press can land in the wrong
window.

## 3. Handing over the text safely

The task comes from speech recognition, or from the clipboard, and may contain anything.

- Program and arguments as a list, never one line of text for a shell. **Windows has two traps:** programs installed with npm are often `.cmd`
  files, which run through `cmd.exe` with its own rules for `&`, `|`, `%` and `"`; and a terminal started with a command line reads it once
  more. Windows Terminal, for example, uses `;` to separate its own commands **[H, to be tested]**. Test D4 covers this.
- A text that begins with `-` gets a plain word in front (`safe_prompt`, exists **[C]**).
- Long texts: write a file in NEXUS's own data folder and give "Read the task in <file>". Windows limits the length of a command line.
- Never add an option that switches checks off.

## 4. What the owner should be told

| State | Proof | Sentence |
|---|---|---|
| Opened | process and window exist | none yet |
| Working | start report from the hook | "Claude is on it, sir." |
| No report after 10 s | | "Claude opened, but I can't see that it started." |
| Needs you | permission event | "Codex needs your permission." |
| Finished | stop, no work left | "Claude has finished." |

Antigravity has no event for a waiting permission. Its own settings can ring the terminal bell and show a desktop message **[D]**.
