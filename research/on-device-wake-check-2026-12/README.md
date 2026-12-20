# On-device second check for the NEXUS wake word (research, December 2026)

NEXUS hears its name with a small always-on model (openWakeWord architecture, our own "Nexus" classifier), then
checks the sound with speech-to-text before waking. That check ran on Groq's free cloud tier (100 requests a day on
the test key) or on a local Python speech engine that needs 2-3 s. When Groq's quota ran out, real calls were refused
four times in a row.

This research asks: **how do commercial assistants check a possible call, and what can NEXUS do on the laptop,
today, with no new training and no new downloads?**

## Files

| File | What it covers |
| --- | --- |
| [01-problem-and-evidence.md](01-problem-and-evidence.md) | What went wrong, from the logs |
| [02-two-stage-wake-words-state-of-the-art.md](02-two-stage-wake-words-state-of-the-art.md) | Apple, Google and Amazon: how the second check is done |
| [03-query-by-example-and-dtw.md](03-query-by-example-and-dtw.md) | Matching a sound against a few recorded examples |
| [04-speaker-verification.md](04-speaker-verification.md) | "Is it the owner's voice?": Personalized Hey Siri, WeSpeaker |
| [05-measurement-on-nexus-features.md](05-measurement-on-nexus-features.md) | Our experiment on 48 clips and what it changed |
| [06-methods-without-groq.md](06-methods-without-groq.md) | Eight ways to stop depending on one cloud service |
| [07-decision-table-and-shadow-rollout.md](07-decision-table-and-shadow-rollout.md) | The design built, and how it gets switched on safely |
| [08-open-questions-and-next-experiments.md](08-open-questions-and-next-experiments.md) | What is not known yet and how to find out |
| [probe_take_distance.py](probe_take_distance.py) | The analysis script used in file 05 |

## Short answer

1. **The commercial assistants use a second check.** Apple's Hey Siri has a two-pass detector on the device, plus a
   speaker check. Google describes a two-stage cascade on mobile devices. Amazon adds a cloud verification for Alexa.
2. **NEXUS can check on the laptop in about a millisecond.** It compares the wake model's own features with the
   owner's setup takes (dynamic time warping) and adds the Voice Lock speaker score.
3. **The word comparison alone is weak.** The raw features make every word look alike. Normalising the window helps,
   but same-voice sound-alikes ("Texas", "Necklace") can still pass, so the voice must agree too.
4. **It starts in shadow mode.** It only logs until a day of the owner's real use sets the cut-offs.

The implementation is in the WINDOWS repository: `src-tauri/src/local_wake_check.rs`, changes 256-259, plan 252.
