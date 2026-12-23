# 07. Sources

All opened or searched on 2026-12-23. "Read" = the page was fetched. "Part" = fetched, but shortened by the tool. "Extract" = only seen in search
results. Statements from extracts should be checked on the page before code depends on them.

## Speech

| Source | Used for | How |
|---|---|---|
| https://console.groq.com/docs/speech-to-text | prompt, confidence values, billing, prices | read |
| https://console.groq.com/docs/rate-limits?tab=free | limits per model | read; the kind of account is unclear |
| https://www.activepieces.com/blog/groq-free-tier-daily-request-limits-2026-guide | lowering of the free limits | extract, third party |
| https://developers.openai.com/cookbook/examples/whisper_prompting_guide | how hints work | extract |
| https://developers.openai.com/cookbook/examples/whisper_correct_misspelling | hint or correction | extract |
| https://developers.deepgram.com/docs/keyterm | keyterms | read |
| https://developers.deepgram.com/docs/models-languages-overview | en-IN, hi, te | read |
| https://deepgram.com/pricing | starting credit | extract |
| https://arxiv.org/abs/2305.15760v1 | Svarah, Indian English | extract |
| https://arxiv.org/abs/2512.10967v1 | clinical speech, Indian languages | extract |
| https://sarvam.ai/blogs/asr | Saaras V3 | extract, maker's claim |

## Understanding

| Source | Used for | How |
|---|---|---|
| https://console.groq.com/docs/structured-outputs | strict and loose schemas, models | part |
| https://community.groq.com/t/structured-outputs-ignored-by-openai-gpt-oss-120b/687 | doubts about schemas | extract, user report |
| https://docs.voiceflow.com/docs/llm-intent-classification-method | mixed design | extract |
| https://arxiv.org/pdf/2608.30738 | "outside" and "unclear" | extract, preprint |
| https://arxiv.org/pdf/2608.20371 | when to use which method | extract, preprint |

## Agents

| Source | Used for | How |
|---|---|---|
| https://code.claude.com/docs/en/cli-reference.md | start with a task, modes | part |
| https://code.claude.com/docs/en/headless.md | background, permissions | read |
| https://code.claude.com/docs/en/deep-links.md | link | read |
| https://code.claude.com/docs/en/hooks.md | events | part (about an eighth) |
| https://learn.chatgpt.com/docs/non-interactive-mode.md | `codex exec` | read |
| https://learn.chatgpt.com/docs/hooks.md | events, approval | part |
| https://learn.chatgpt.com/docs/reference/commands.md | link | read |
| https://learn.chatgpt.com/docs/developer-commands?surface=cli | start with a task | summary only |
| https://github.com/openai/codex/issues/24135 | MCP in `exec` | extract, user report |
| https://antigravity.google/docs/cli/headless.md | background, modes | read |
| https://antigravity.google/docs/cli/reference | `-i`, settings | read |
| https://antigravity.google/docs/hooks.md | events, files | read |
| https://github.com/google-antigravity/antigravity-cli/issues/76 | missing output | extract, user report |
| https://discuss.ai.google.dev/t/stop-and-posttooluse-hooks-in-agents-hooks-json-never-fire-antigravity-ide-1-107-0-windows/178288 | hooks in the IDE | extract, user report |
| https://discuss.ai.google.dev/t/is-invoking-the-official-antigravity-cli-agy-print-from-a-third-party-developer-tool-an-acceptable-use/175462 | terms of use | extract, open question |

`developers.openai.com/codex/...` now leads to `learn.chatgpt.com/docs/...`.

## Windows shutdown

| Source | Used for | How |
|---|---|---|
| https://learn.microsoft.com/windows-server/administration/windows-commands/shutdown | `/t` and `/f` | extract |
| https://learn.microsoft.com/en-us/windows/win32/shutdown/system-shutdown-functions | delay, stop | extract |
| https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-shutdownblockreasoncreate | reasons of apps | extract |

## Notifications

| Source | Used for | How |
|---|---|---|
| https://specifications.freedesktop.org/notification/latest-single/ | Linux | read |
| https://learn.microsoft.com/en-us/windows/win32/api/shellapi/ne-shellapi-query_user_notification_state | state of the shell | read |
| https://learn.microsoft.com/en-us/windows/uwp/design/shell/tiles-and-notifications/toast-desktop-apps | clicks | extract |
| https://learn.microsoft.com/en-us/windows/apps/design/shell/tiles-and-notifications/send-local-toast-other-apps | | **404, not used** |
| https://developer.apple.com/documentation/usernotifications/unusernotificationcenter.md | macOS | extract |
| https://developer.apple.com/documentation/usernotifications/declaring-your-actionable-notification-types.md | buttons | extract |
| https://developer.apple.com/documentation/usernotifications/asking-permission-to-use-notifications | | **only the title came, not used** |
| https://learn.microsoft.com/en-us/dotnet/ios/app-fundamentals/user-notifications | signing | extract, second hand |
| https://developer.apple.com/forums/thread/804854 | background programs | extract, user report |
| https://v2.tauri.app/plugin/notification | plugin | read |
| https://v2.tauri.app/release/notification/all-versions/ | plugin history | read |
| https://docs.rs/notify-rust/latest/notify_rust/ | library | read |
| https://docs.rs/objc2-user-notifications/0.2.0/index.html | library | extract |
| https://raw.githubusercontent.com/Choochmeque/tauri-plugin-notifications/main/README.md | library | read |

## Not found

- An independent 2026 comparison of cloud engines on Indian English.
- A measurement of how far confirmation questions reduce wrong actions in voice assistants.
- A written statement whether `codex "task"` sends the text at once.
- A link that opens Antigravity.
