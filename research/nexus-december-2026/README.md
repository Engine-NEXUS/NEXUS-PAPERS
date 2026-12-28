# NEXUS, December 2026: what was changed, how it was tested, and where it stands

**Changes 285 to 303** · 26 to 28 December 2026 · written 28 December 2026

## Abstract

In three days a voice assistant for Windows was repaired and extended in sixteen steps. Most were not new inventions: slow or silent failures were
measured and removed, and parts of three open projects were brought in with their licences. This folder records each step with its question, data, result and
limits, and compares the outcome with eleven rivals.

Four results stand out:

1. **Settings before models.** The local speech engine became 4.6 times faster on short commands (1,964 to 425 ms) by using one thread instead of sixteen, with the
   same words in all 31 recordings.
2. **The gate behind the model.** Of ten calls one woke the assistant. The wake model had noticed eight; a second check refused seven, because it was given
   half a word. Half a second of added silence raised it from 1 to 27 of 29.
3. **Hearing is now the limit, not understanding.** Project names from 77,780 public projects are found from text in about 98 to 99 % of cases, from sound in 79 %.
4. **Safety belongs in one place.** 18 of 40 risky requests ran without a question while six places decided. With one place, checked by the compiler, none does.

By the author's own estimate the average over thirteen areas rose from **2.5 to 3.2 of 5**. One open rival, Benson, is estimated higher (3.5).

## The papers

| # | Paper | Changes | Main number |
|---|---|---|---|
| 01 | [The same request in other words](01-the-same-request-in-other-words.md) | 285 | 56.6 % to 92 % right on the first try |
| 02 | [The speech engine on one thread](02-the-local-speech-engine-on-one-thread.md) | 286 | 1,964 to 425 ms |
| 03 | [The two wake gates](03-the-two-wake-gates.md) | 287 | 1 to 27 of 29 calls read |
| 04 | [A call without a command, and the orb](04-a-call-without-a-command-and-the-orb.md) | 288, 289 | 17.5 to 4.0 s |
| 05 | [Close, undo, numbers](05-close-undo-and-numbers.md) | 290, 291 | 14 of 14 live |
| 06 | [Reading while you speak](06-reading-while-you-speak.md) | 292, 293 | 540 to 403 ms, same words |
| 07 | [Steps that worked](07-steps-that-worked.md) | 294 | second time without a model |
| 08 | [One place that asks](08-one-place-that-asks.md) | 295, 297 | 18 to 0 of 40 risky requests |
| 09 | [Project names for everyone](09-project-names-for-everyone.md) | 296, 298 | 99 % from text, 79 % from sound |
| 10 | [Two independent cloud tests](10-two-independent-cloud-tests.md) | on 296 | 12,686 sentences |
| 11 | [Where is the save button?](11-where-is-the-save-button.md) | 299 | 30 of 32 live, 93 ms |
| 12 | [Any AI service can think](12-any-ai-service-can-think.md) | 303 | 13 services, one table |
| 13 | [All test evidence](13-all-test-evidence.md) | all | every count, and what failed or was not run |
| 14 | [NEXUS and its rivals](14-nexus-and-its-rivals.md) | all | 13 areas, 11 rivals |

Raw data: [A, live questions](appendix-a-live-questions.md) · [B, tests by name](appendix-b-tests-by-name.md) ·
[C, sentences by feature](appendix-c-sentences-by-feature.md)

Changes 300 to 302 (more wordings, a page for AI cost, larger tasks) were still being built elsewhere when this was written and are not part of it.

## How the measurements were made

- **Blind sets.** Where possible, test data was written before the rule, and the first try is quoted.
- **Same data before and after.** Where that was not possible, the table says so.
- **A separate copy of the app** was used for live tests, with its own settings and no private keys.
- **Deliberate breaks.** For several changes the new code was broken on purpose, to see whether a test notices.
- **Three words are kept apart:** *tested* (automatic), *live* (in the running app), *not tested*.

## Limits that hold for all of it

- One laptop, mostly computer voices, mostly English.
- One person built, tested and rated it.
- Most changes had not been committed or released when this was written. The status is noted in the project's own change notes.

Private recordings, keys and logs are not part of this folder.
