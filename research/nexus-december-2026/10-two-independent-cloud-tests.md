# 10: Two independent tests with 100 and 300 projects

2026-12-28 · two separate cloud machines (Linux) · 12,686 sentences on change 296, before change 298 existed

## Why

The author of a rule is a poor judge of it. Two separate sessions got only the change and the task: test it with many projects, report every miss, repair
what is general. They had no contact with each other. This file keeps their numbers, because the sessions themselves are to be deleted.

Both used the real, unchanged parser and lookup, not a copy.

## Session A: 100 projects, 15 commands, 5,190 sentences

The names are of well-known public projects, **written down from memory and not checked online**. Five exist under two owners. 150 sentences are repeats because
of these shared names.

| Result | Before 296 | With 296 | With the session's repairs |
|---|---:|---:|---:|
| Right project | 1,748 (33.7 %) | 3,996 (77.0 %) | **4,512 (86.9 %)** |
| Asked "which one", correctly | 202 (3.9 %) | 364 (7.0 %) | 404 (7.8 %) |
| Asked although only one fits | 32 (0.6 %) | 17 (0.3 %) | 0 |
| Not found | 176 (3.4 %) | 250 (4.8 %) | 245 (4.7 %) |
| **Wrong project** | 119 (2.3 %) | 105 (2.0 %) | **2 (0.04 %)** |
| Not understood | 2,913 (56.1 %) | 458 (8.8 %) | 27 (0.5 %) |

Before change 296, by the way of saying the name:

| How it is said | Sentences | Right | Wrong | Not understood |
|---|---:|---:|---:|---:|
| As written | 1,500 | 83.5 % | 0 | 7.6 % |
| "the … repo" | 1,500 | 6.4 % | 6.5 % | 86.3 % |
| One likely mishearing | 1,500 | 21.7 % | 0.7 % | 60.7 % |
| Split into words | 690 | 10.6 % | 1.4 % | 85.9 % |

The old version worked for people who speak like a keyboard, and for nobody else.

Further groups: 90 sentences with dots in the name, 300 with made-up projects, 600 with projects not in the list, 36 comment texts, 980 lines of ordinary
talk, 120 short names, 54 ordinary commands.

Time per sentence: median 4.49 ms, longest 15 ms (debug build).

**Main find:** all wrong projects were in "comment on pull request", the one command that acted without asking. The session then built the question; the full
suite passed (4,380 passed, 0 failed), as did 76 screen tests and 69 GitHub tests.

## Session B: 300 projects, 8 commands, 7,496 sentences

Here the question was what happens as the list grows.

| Projects in the list | 30 | 100 | 200 | 300 |
|---|---:|---:|---:|---:|
| Sentences | 728 | 2,512 | 5,008 | 7,496 |
| Right | 87.1 % | 79.1 % | 77.6 % | 73.1 % |
| Asked, correctly | 0 | 200 | 552 | 1,109 |
| Wrong project | 9 (1.2 %) | 24 (1.0 %) | 60 (1.2 %) | 123 (1.6 %) |
| Not found | 52 | 179 | 307 | 430 |
| Not understood | 29 | 83 | 132 | 211 |

**With more projects the assistant asks more often; it does not guess much more often.** That is the wanted behaviour.

By kind, at 300 projects:

| How it is said | Wrong |
|---|---:|
| Full name | 0 of 4,800 |
| One slip | 107 of 2,400 (4.5 %) |
| Only the first two words | 16 of 296 (5.4 %) |

95 of the 123 wrong ones ran without a question. Of 3,000 clearly spoken comments 9 went to a wrong project.

With the session's repairs: right 5,476 → 5,805, wrong 123 → 56, asked needlessly 90 → 31, not understood 211 → 51.

**Main find:** only 300 projects were ever read. An account with 301 lost one, silently.

Time per sentence: 0.61 to 0.66 ms in the median, 2.1 ms at most (release build).

## What became of it

| Find | Where it is now |
|---|---|
| Comments must ask first | in the one place that asks (paper 08) |
| Only 300 projects read | all are read, page by page (paper 09) |
| "The … repo", slips, split words | the new lookup (paper 09) |
| Wrong project for a number that differs | a number must be the same (paper 09) |

The patches themselves were not taken over word for word: change 298 replaced the code they repair. Nothing of the two sessions is lost.

## Limits

- Text only. No sound, no real account, nothing sent to GitHub.
- The slips were invented by the sessions, not recorded.
- Both ran on Linux; the parser is the same, the rest of the app is not.
