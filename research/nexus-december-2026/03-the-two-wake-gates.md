# 03: Ten calls, one answer: the two gates behind a wake word

**Change 287** · 2026-12-27 · measured on synthetic calls at three loudness levels and live

## Question

The wake model had been trained with thousands of recordings, yet of ten real calls only one woke the assistant. Is the model bad?

## Finding

No. The log of those ten calls:

| Step | Calls |
|---|---:|
| Spoken | 10 |
| Noticed by the wake model | 8 |
| Passed the second check | **1** |

The seven that were refused had scores of 0.694 to 0.911. A second check reads the words, and it read "Hey,", "Hey Nixie", "Yes. No.", "Okay." The loss was
behind the model, not in it.

## Why the second check heard half a word

- The model often fires while the word is still being spoken: in 18 of 20 synthetic calls, 100 ms early in the median, 280 ms at most.
- The local speech engine loses the last word when the sound stops inside it. A call is only that word.
- The second reading used the same cut-off sound, and had 0.7 s, while the engine needs 0.5 to 1.2 s.
- A quiet voice was removed by the noise gate before the model saw it.

## What changed

| Gate | Before | Now |
|---|---|---|
| Sound given to the check | cut where the model fired | plus 0.5 s of silence |
| Second reading | the same sound, 0.7 s | sound that came 300 to 600 ms later, 1.5 s |
| Quiet voices | noise gate taken from the device profile | a new chain, gate 0.0007, gain up to 20 |
| A sure score (0.90 or more) in a quiet room | woke unread | is read first, about 0.6 s |

The finer chain lets more other words through. It therefore runs only while a second check reads every call.

## Results

**The check**, synthetic voices, calls cut where the model fires:

| | Name read |
|---|---:|
| As sent before | 1 of 29 |
| With added silence | **27 of 29** (about 0.58 s) |
| Second reading | 23 of 23 (about 0.7 s) |
| Other words read as the name | 0 of 29 |

**The model with each chain**, 45 calls and 130 other words:

| Peak loudness | Old: calls noticed | New: calls noticed | Old: other words passed on | New: other words passed on |
|---:|---:|---:|---:|---:|
| 0.06 | 39 | 44 | 6 | 13 |
| 0.03 | 10 | 43 | 1 | 15 |
| 0.015 | **0** | **39** | 0 | 13 |

**Live**, separate test copy, synthetic voices:

| | Result |
|---|---:|
| Calls at peak 0.12, 0.03 and 0.015 | 9 of 10 woke, 0.47 to 0.60 s after being noticed |
| Other words chosen because they score high (Texas, Netflix, Necklace, Lexus, …) | 0 of 12 woke |

**Tests:** 275 passed. Five deliberate breaks (no silence, old sound for the second reading, old trimming, fine filter without a check, sure calls
unread) were each caught by their own test.

## Limits

- The live run after the repair used computer voices. Ten real calls before it are the only counted human ones.
- Hours of ordinary room sound were not measured, so there is no false-alarm rate per hour.
- "Texas" (0.916) woke the assistant once in an uncounted run: a compiler was slowing the laptop and the check ran out of time.

## Where it is

`src-tauri/src/wakeword_oww.rs`, `src-tauri/src/stt.rs`, `src-tauri/src/wake_dsp.rs` (233 lines, 6 tests), `src-tauri/resources/oww/dsp_spec.json`.
