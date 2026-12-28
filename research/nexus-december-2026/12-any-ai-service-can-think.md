# 12: Hearing, seeing, thinking: three jobs, three services

**Change 303** · 2026-12-28 · tested with stand-in services, not with paid accounts

## Question

The app is open source. Not everybody can pay for the same AI service, and many already have one. Can any service do the thinking, without a separate
program for each?

## The split

| Job | Done by | Why it stays there |
|---|---|---|
| Hearing | Groq, or the laptop | sound needs its own kind of model and must be very fast |
| Seeing | Gemini | pictures; the free allowance is enough for one person |
| **Thinking** | **the service the user chooses** | answers and decisions differ most in quality and price |

Until somebody chooses, the free services take turns, as before.

## What was found first

The settings page already offered ten services. **It did nothing.** The choice was never saved, no code read it, saving five of the keys failed, and the page
hid the error. A list of features taken from the screen would have counted it as finished.

## Approach

**One table.** Thirteen entries: Groq, Gemini, Cerebras, Claude, OpenAI, Grok (xAI), Muse Spark (Meta), DeepSeek, GLM (Z.ai), Mistral, OpenRouter, Ollama on the
own computer, and "another service" with its own address. Nearly all speak the same format, so a new one is one row. Claude has its own.

**An unknown field is not an error.** A service that rejects a field is asked once more with only the basic fields, and that is remembered. This is what makes
"any service" work.

**A failing service is not a dead end.** If the chosen one refuses, is empty or slow, the free ones answer.

**Keys** go only to an `https` address or to a program on the same computer.

## Results

| Test | Result |
|---|---|
| Addresses of eight online services, with an invalid value in place of a key | all exist and refuse it |
| Stand-in service chosen in the real settings, model list read, test button | worked |
| Two questions, answer streamed and spoken | first words after 0.09 and 0.19 s |
| The service switched off | the fallback answered after 2.7 s |
| An address without `https` | refused |
| A wrong Claude key | refused by Anthropic, not saved |
| A wrong Grok key | **was saved** in that run: the service reports it as error 400. Repaired, covered by a test |
| Tests of the module | 9 |

The two times show the way through NEXUS alone. A real service adds its own time.

## Limits

- **No answer from a real Claude, GPT, Grok, Muse Spark, DeepSeek, GLM or Mistral was measured.**
- 2.5 s before a free service is asked as well is a guess.
- A subscription to a chat app is not a key for its interface.

## Where it is

`src-tauri/src/thinker.rs` (693 lines, 9 tests), `src-tauri/src/router.rs`, `frontend/src/settings-sidebar/hub/ApiKeysPage.tsx`.
