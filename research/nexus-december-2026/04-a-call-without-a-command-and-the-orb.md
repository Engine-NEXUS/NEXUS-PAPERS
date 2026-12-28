# 04: Silence after a call, and an orb that vanished

**Changes 288 and 289** · 2026-12-27 · measured live

## Question

Somebody says the name and then nothing. The orb disappeared, came back, and only 17.5 s later the assistant said it had not heard anything. Why?

## Cause: four small faults in a row

1. The end of the name is in the recording. One or two pieces of 80 ms counted as the start of a command, so the recording could end neither as
   "silence" nor as "nobody spoke". It ran for its full 10 s.
2. The screen gave up on its own after 8 s and hid the orb.
3. The empty recording opened a second one, and the orb came back.
4. The answer came only after the second one.

Each part behaved as designed. Only the sum was wrong.

## What changed

- After a call NEXUS waits 4 s (50 pieces of 80 ms). Somebody who is just starting to speak is not cut off.
- A short sound at the very start, followed by quiet, is the end of the name. A sound that goes on is the command itself.
- An empty recording is answered at once, with the orb in place.
- When the orb is closed, it pulls back in 420 ms and stays solid until the last 60 ms.

## Results

| Case | Before | After |
|---|---|---|
| Name, then silence | 17.5 s, orb gone and back | **4.0 to 4.1 s**, orb stays (5 calls) |
| Command 2 s after the call | not measured | understood |
| Command 3.2 s after the call | not measured | understood (2 calls) |
| A cough after 1 s | not measured | 4.8 s, orb stays (2 calls) |
| Name and command in one breath | wrong answer | right (4 of 4) |
| Name right after a command | ignored | woke |
| Orb seen moving while still solid | **0 ms** (3 of 3) | 216 to 250 ms (11 closes) |
| "Call, close, call, close" | not measured | 8 of 8 calls woke |

**From sound:** 80 synthetic recordings of 40 commands, 79 right, median 509 ms, longest 1,042 ms. The miss: "track Claude" heard as "track plot".

**Tests:** 386 Rust tests, 1,457 screen tests, 12 deliberate breaks, all caught.

## Four more faults found by the live run

| Seen | Cause |
|---|---|
| The name right after a command was ignored | Command and wake check shared one connection whose thread sleeps between commands |
| "Nexus what time is it" failed | The end of the name was written as a list number, "6. What time is it" (5 of 24 recordings) |
| "Turn on ghost mode" was refused | A correction produced "ghost mode mode" |
| "Stop tracking Claude" was answered with a shutdown message | Two features shared the word "stop" |

## Limits

- Synthetic voices. The real room and voice were not counted.
- Commands that would touch windows, music or files were only recognised, not carried out, in this run.

## Where it is

`src-tauri/src/wakeword_oww.rs` (`CALL_WAIT_CHUNKS`, `name_tail`, `no_command_yet`), `frontend/src/audio/recorder.ts`, `frontend/src/stage/stageLeave.ts`.
