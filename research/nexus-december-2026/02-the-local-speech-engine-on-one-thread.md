# 02: Sixteen threads were slower than one

**Change 286** · 2026-12-27 · measured on 31 real recordings and in the running app

## Question

"Power off the laptop" took about seven seconds. Which part of the way from voice to action is slow?

## Where the time went

| Part | Time |
|---|---:|
| Working out the command | 3 to 89 ms |
| Turning speech into text on the laptop | 2 to 5 s |

The engine is Moonshine (medium, streaming) on ONNX Runtime. It started one thread per processor core, 16 on this machine. A command of one or two
seconds is too little work to divide: the threads mostly waited for each other, and kept 15 cores busy doing it.

## Method

- The same recordings were read with 16 threads and with 1 thread, on the same laptop, on battery.
- 30 recordings of one speaker (6 short commands, 12 clips under 3.5 s, 18 longer sentences; the groups overlap) and one recording of 24 s.
- The text was compared as well as the time: a faster engine with other words would be no gain.

## Results

| | 16 threads | 1 thread | Faster by |
|---|---:|---:|---:|
| 6 short commands, median | 1,964 ms | 425 ms | 4.6 × |
| 12 clips under 3.5 s, median | 3,360 ms | 677 ms | 5.0 × |
| 18 longer sentences, median | 4,259 ms | 1,495 ms | 2.8 × |
| One recording of 24 s | 15,913 ms | 8,452 ms | 1.9 × |
| Two commands at once | 1,673 and 3,108 ms | 481 and 811 ms | |
| Cores in use | 15 | 1 | |
| Private memory | 421 MB | 395 MB | |

The words were identical in all 31 recordings.

## A second delay

The app kept its connection to the engine for 90 s; the engine closed it after 5 quiet seconds. The first "are you ready?" of nearly every command
therefore failed, and the app slept 300 ms before asking again (11 of 12 commands). The engine now keeps the connection for 120 s.

| Live, separate test copy, debug build | One thread | With the connection fix |
|---|---:|---:|
| Understood and answered | 12 of 12 | 8 of 8 |
| Speech to text, median | 1,078 ms | 795 ms |
| Commands with the 300 ms sleep | 11 | 0 |

## What to learn from it

- "Use all cores" is a default for long work, not for a two-second clip.
- The gain cost no memory, no new model and no accuracy. Settings should be measured before models are exchanged.
- The second delay was invisible in the benchmark, because a benchmark never pauses for five seconds.

## Limits

- One laptop, one speaker, on battery. Processors with fewer or other cores were not measured.
- It makes hearing faster, not better.

## Where it is

`src-tauri/src/lazy_stt.rs` (`stt_child_env`), `server/stt_server.py`; the test `the_local_engine_runs_on_one_thread` fails when the setting is lost.
