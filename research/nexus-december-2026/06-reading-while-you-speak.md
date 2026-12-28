# 06: Reading the words while they are spoken

**Changes 292 and 293** · 2026-12-27 · idea and structure from Opensky (MIT) · measured on 36 recordings and live

## Question

After the last word the assistant waits 0.4 s to be sure the speaker has finished, and only then starts to read. Can the reading overlap with the
speaking without changing a single word?

## Two steps

**Step 1: read in the pause.** Reading starts after 0.16 s of silence. If the speaker goes on, it is thrown away. At most two attempts per turn, for
commands up to 6 s. A sentence that is already a whole command ends the turn after 0.4 s, even if the assistant had begun to wait longer.

**Step 2: read while speaking.** The engine gets a piece every 0.4 s and keeps what it has worked out. In the pause only the rest is left. If the engine
is busy, the next piece waits and grows. If a piece is lost, the whole recording is read as before.

Only the engine on the laptop does this. A cloud service would be charged for every piece. Nothing waits in the audio callback.

## Results

36 recordings: 18 commands, two computer voices.

| End of speech to words | Whole recording in the pause | Read while speaking |
|---|---:|---:|
| Middle value | 540 ms | **403 ms** |
| Slowest | 941 ms | **514 ms** |
| Same words as reading the whole recording | 36 of 36 | **36 of 36** |

Live in the test copy (debug build):

| Command | Before | Step 1 | Step 2 |
|---|---:|---:|---|
| Close it | 0.92 s | 0.65, 0.71 s | 0.58, 0.60, 0.65 s |
| What is the volume? | 1.19 s | 0.98, 0.99 s | 0.77, 0.79 s |
| How much battery do I have left? | 1.52 s | 1.32 s | 1.10, 1.16, 1.34 s |
| Put this window in the top right corner | 1.64 s | 1.41 s | 0.71, 0.73 s |

The first 0.4 s of every value is the pause itself. The remaining work is now almost independent of the length of the command.

## A detail that mattered

Without half a second of added silence at the end, 2 of 12 commands lost or changed their last word. It is the same weakness of the engine as in
paper 03, found a second time.

## Cost

About 0.2 s more computing per command. No cloud request, no new model.

## Limits

- Computer voices speak without hesitation. A person who pauses in the middle was not measured.
- Middle values of step 2 come from the engine alone with a calculated clock; the live table has one to three runs per command.
- With a cloud engine nothing changes.

## Where it is

`src-tauri/src/early_words.rs` (325 lines, 3 tests), `/listen` in `server/stt_server.py`. `NEXUS_NO_EARLY_WORDS=1` turns it off for measuring.
