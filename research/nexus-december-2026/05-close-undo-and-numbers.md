# 05: Close it, undo that, click 12

**Changes 290 and 291** · 2026-12-27 and 28 · code taken from bungeejump and Opensky · measured live

## Question

Can parts of other open projects be moved into a different application without copying their faults, and without two programs fighting over the
microphone?

## Approach

A whole project cannot be dropped in: each has its own window, microphone and settings. Single parts can. For every part:

1. note the exact commit and licence;
2. take its tests or example sentences as the guide;
3. leave out phrases that already mean something else here;
4. claim a result only when it was seen;
5. add a row to `THIRD_PARTY_NOTICES.md`.

| Part | Source | Licence | Here |
|---|---|---|---|
| Close, place, undo, redo, again | bungeejump `bec5979`: `reflex.rs`, `undo.rs`, `apply_back` | Apache-2.0 | `window_actions.rs`, 869 lines, 6 tests |
| Numbers on controls | Opensky `f52d97f`: `controls/numbers.js` | MIT | `screen_numbers.rs`, 416 lines, 4 tests |

## What was wrong

"Close it" and "close everything" looked for an app with that name. "Close all windows" asked about shutting down. "Undo that" knew files only.

## Rules of the new part

- The last 8 requests are kept, in memory only. "Undo" reaches back 5 minutes, "open it again" 30.
- Closing several windows says which ones, waits for a yes, and closes exactly those.
- What cannot be taken back (typing, a click, a message) is said, not pretended.
- At most 48 numbers, for 20 s, used once. A control that sends, deletes, pays or signs in gets no number.

## Results

| Test | Result |
|---|---:|
| Window commands, live, first day | 14 of 14 |
| All window commands again, second day | all right, voice after 0.06 to 0.08 s, 0.44 s when a program has to start |
| Reading the controls of a real window | 116 controls in 124 to 206 ms, 48 numbered |
| "Show numbers", "click 3" on real buttons (paper 08) | pressed the right one |
| Tests of the touched parts | 1,582 passed |

## Limits

- Opening a browser again needs key presses, which the hidden test desktop refuses.
- Undo of the volume, of a tab and of minimising, and a second monitor, were not run.
