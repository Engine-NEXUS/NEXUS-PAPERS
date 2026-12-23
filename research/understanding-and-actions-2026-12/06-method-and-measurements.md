# 06. Method and measurements

## What was run

| | |
|---|---|
| Code | NEXUS-Win, commit `3e9842b` |
| Computer | Linux container, 4 cores, 15 GB. Not the owner's laptop |
| Build | `cargo test --lib --no-run` failed with 9 errors on Linux. A scratch copy with three changes was built; the repository was not changed |
| Parser | 93 sentences, one unit test that prints the result; then `parse_loose`, how-to card, `parse_casual`, `parse_weak`, in the order of the app |
| Unit tests | nine groups by name, one thread each |
| Speech | 18 sentences × 2 Edge voices, converted to 16 kHz mono; `moonshine-voice` 0.1.6 |
| Comparison | lower case, only letters, digits and spaces; a sentence is right when all words agree |

## Clips that were wrong

| Sentence | Medium | Small |
|---|---|---|
| Power off the laptop. | Power **of** the laptop (both voices) | right |
| Type for me. | right | **Tied** for me (one voice) |
| When Claude is finished, ... | When **cloth** is finished (both) | **cloth** (one) |
| Give Claude this task, ... | **cloth** (both) | **cloth**, **plot** |
| Give Codex this task, ... | **codecs** (one) | **Cadets**, **codecs** |
| Give Antigravity this task, ... | right | "anti-gravity **disc** task" (one) |

"Ask Claude to fix the failing test", with the same name, was right in every run. The words around a name matter.

## Limits of this study

- The sentences for the parser were written by the same study that then judged them. They show gaps; "5 of 24" is not a rate for real use.
- Computer voices are not people. No clip of the owner was used.
- Groq was not run: the test key was rejected (401).
- Causes on the owner's laptop are concluded from the code. Its log, settings and version were not seen.
- Web pages were read through a tool that shortens long pages. Marks in the texts say which statements come only from extracts.

## To repeat

1. Check out the commit and make the three changes described in NEXUS-Win, `docs/research/understanding-and-actions-2026-12-23/07-platform-builds.md`
   (not needed on Windows).
2. Add a test that calls `intent_parser::parse_deterministic` for each line of a file. The sentences are in document 08 of the same folder.
3. For speech: `get_model_for_language("en")`, then the same with `ModelArch.SMALL_STREAMING`, and compare the returned folders.
