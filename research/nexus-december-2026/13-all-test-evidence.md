# 13: All test evidence for changes 285 to 303

2026-12-28 · one laptop (Windows 11, 16 logical cores) · everything below was run on the final code of the day, unless a date is given

## 1. The final run of the automatic tests

| Suite | Passed | Failed | Not run | What it covers |
|---|---:|---:|---:|---|
| Rust, main library | **4,558** | 0 | 99 | all of the app's logic |
| Rust, integration programs | 21 | 0 | 7 | offline commands, user commands, a whole voice turn from a sound file |
| Rust, desktop control on its own | 166 | 0 | | the parts that touch windows and controls |
| Rust, agent watch on its own | 133 | 0 | | when a coding agent counts as finished or closed |
| Screen (TypeScript) | **1,469** in 149 files | 0 | | orb, captions, settings |
| Contributor setup | 50 | 0 | | a new developer's copy never touches private data |
| Python | 59 | 0 | 12 files | sound chain, voice scoring, trial tools |
| TypeScript and shipped-feature compile checks | clean | | | |

Notes on reading this table:

- The two "on its own" suites compile parts of the main library a second time. **The rows must not be added up.**
- The 99 tests that were not run are marked so in the code: they need a microphone, a key, a real window or a person.
- 12 Python test files did not start: eleven need packages that are not installed on this laptop, one asks for a person.
- The server's own tests were not run here either, for the same reason. They were green on the public build service for the last cloud branch.
- Rust tests run one after another inside a process, because several share state. The full run took 2 min 26 s in four processes.

## 2. The project's own checks

`node scripts/ci-local.mjs --fast` runs 45 checks (without the Rust tests of section 1). **38 passed, 7 failed**, in 8.1 minutes.

| Failed check | Reason on this laptop |
|---|---|
| Server: type check, tests | the server folder's packages are not installed |
| Four wake-word training checks | the package numpy is not installed |
| Agent and memory unit tests | the package pytest is not installed |

These seven failed before the changes too. They say nothing about the code, neither good nor bad.

## 3. Deliberate breaks

A test that cannot fail proves nothing. The code was broken on purpose and the tests had to notice.

| Area | Breaks | Noticed |
|---|---:|---:|
| Wake gates (287) | 5 | 5 |
| Call without a command (288) | 12 | 12 |
| Contributor setup | 17 | 17 |
| Agent watch | 8 | 8 |

## 4. Data used

| Data | Amount | Used for | Paper |
|---|---:|---|---|
| Public project names | 77,780 (28,078 from India) | finding a project by name | 09 |
| Sentences built from them | 48,784 (33,592 before, 15,192 after) | the same | 09 |
| Sentences in the two cloud tests | 12,686 | the same, independently | 10 |
| Everyday wordings, checked on every run | 988 | reaching the right feature | 01 |
| Blind wordings | 187 and 131 | the honest first try | 01 |
| Talk that must do nothing | 75 | false starts | 01 |
| Sentences heard in a living room | 119 | false starts | 01 |
| Risky requests | 40 | asking first | 08 |
| Button names | 595 | asking first, never pressing | 08 |
| Sentences while a question is open | 92 (68 requests, 24 unclear) | not mistaking a request for an answer | 08 |
| Sound clips with project names | 144, nine accents | hearing | 09 |
| Spoken commands, computer voices | 80 and 80 | from sound to feature | 01, 04 |
| Spoken commands for reading while speaking | 36 | same words, less time | 06 |
| Real recordings of one speaker | 31 | speed of the engine | 02 |
| Synthetic calls, by loudness | 45 × 3 | wake word | 03 |
| Other words, by loudness | 130 × 3 | false calls | 03 |
| Live questions "where is …" | 32, run twice | pointing | 11 |

The amounts in this table are today's. A set may have grown since the paper it belongs to was measured.

## 5. Live runs in the running app

| Date | What | Result |
|---|---|---|
| 26 Dec | 33 turns: laptop, alarms, saved facts | second round right on all |
| 27 Dec | commands from recordings, one thread | 12 of 12 and 8 of 8 |
| 27 Dec | calls at three loudness levels | 9 of 10 woke; 0 of 12 other words |
| 27 Dec | silence after a call | 4.0 to 4.1 s, 5 of 5 |
| 27 Dec | call, close, call, close | 8 of 8 |
| 27 Dec | 16 spoken commands carried out | all |
| 27 and 28 Dec | window commands | 14 of 14, then all again |
| 28 Dec | real buttons on the visible screen | 26 of 26 |
| 28 Dec | requests while a question is open | 4 of 4 |
| 28 Dec | "where is …", five programs | 24, then 30 of 32 |
| 28 Dec | a stand-in AI service | chosen, answered, fell back |

## 6. What failed on the way

A record of successes only would mislead. Found by live runs, and by no automatic test before:

- brightness worked and was reported as failed;
- a saved fact could not be found again;
- a call right after a command was ignored;
- three requests in a row crashed the program;
- 7 of 32 "where is …" questions were wrong or silent in the first run;
- the choice of an AI service in the settings had never done anything;
- a wrong key was saved because one service reports it with another error number.

Tried and left out: teaching the speech engine the user's project names (49 instead of 52 of 82 right).

## 7. What was not tested

| Not tested | Why it matters |
|---|---|
| **People's voices**, beyond 31 recordings and ten calls of one speaker | nearly all sound was made by computer voices |
| False calls per hour in a real room | needs many hours of ordinary sound |
| Two late repairs of 28 Dec in the running app: British and American spelling of a button ("colors", "Colours"), and the refusal of a wrong key by a service that answers with error 400 | covered by automatic tests only; the last live run was before them |
| A real paid AI service as the thinker | no key was used |
| A "yes" that changes something on GitHub | it would really change it |
| Windows of a browser or an office program, with real presses | only a test window was pressed |
| A second monitor, other laptops, other processors | one machine |
| Languages other than English | out of scope in this cycle |
| A new user installing the app | the weakest row of the comparison |

Raw data: [every live question](appendix-a-live-questions.md), [the tests by name](appendix-b-tests-by-name.md),
[the sentences by feature](appendix-c-sentences-by-feature.md).

## 8. How to repeat it

```
cargo test --lib --features custom-protocol,admin-brain -- --test-threads=1
npx vitest run            (in frontend/)
node scripts/ci-local.mjs --fast
node scripts/contributor-mutation-check.mjs
python scripts/agent-watch-mutations.py
```
