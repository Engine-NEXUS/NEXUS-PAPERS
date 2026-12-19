# 07: The decision table, and switching it on safely

## The check, as built (WINDOWS `src-tauri/src/local_wake_check.rs`)

For every real wake candidate (stage-1 score at or above the evidence floor; barge-in candidates excluded):

1. **Word:** `word_ratio` = DTW distance to the nearest owner take, divided by the takes' spread. It needs 3 or
   more usable takes.
2. **Voice:** the WeSpeaker score against the Voice Lock profile.
3. **Decide:**

| Word ratio | Voice | Verdict | What NEXUS does (in `on` mode) |
| --- | --- | --- | --- |
| ≤ 1.0 | ≥ profile threshold + 0.10 | Wake | wakes at once, with no speech check |
| ≥ 2.5 | ≤ profile threshold − 0.15 | Drop | ignores it; counts as room noise |
| anything else, or a missing score | | Unsure | the existing speech check and rules decide |

**Why both must agree:**

- The word alone lets same-voice sound-alikes through, and would drop guests' calls.
- The voice alone lets the owner's own "Texas" through, and would drop a guest saying "Nexus".
- Requiring both keeps each half's weakness from deciding anything.

## The setting `wakeLocalCheck`

| Value | Behaviour |
| --- | --- |
| `off` | not computed |
| `shadow` (default; also for an empty or unknown value) | computed and logged, decides nothing |
| `on` | a clear verdict decides |

Each candidate writes one log line:
`[WAKE-LOCAL] mode=shadow prob=0.912 takes=10 word=0.734 voice=0.611 verdict=wake`

## The rollout

1. **Setup.** The owner records the ten Voice Lock takes once (Voice Lock itself can stay off). NEXUS keeps the wake
   model's window for each take, inside the sealed voice profile. Nothing leaves the laptop.
2. **Shadow day.** Every call and every false wake gets a `[WAKE-LOCAL]` line. Each line is labelled afterwards:
   a real call or not.
3. **Cut-offs.** Choose the word and voice cut-offs so that no real call is dropped (the priority), then as many false
   wakes as possible are dropped.
4. **Switch to `on`.** Keep watching the log for a week.
5. **Relax the earlier rules.** Then lower the 0.90 floor and the quiet-room rule (change 256) for candidates the
   check calls "yours". Those rules exist only because nothing on the device could listen.

## Safety properties, enforced by tests

- Shadow mode never changes a decision (wiring guard test).
- Barge-in candidates are never scored.
- A profile saved before this feature loads unchanged, and the check stays "unsure".
- Every input that is broken (silence, NaN, a short window, too few takes) gives no score, never a verdict.
- 10 of 10 deliberate breaks were caught by the tests.
