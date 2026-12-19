# 05: Measurement on NEXUS's own features (2026-12-19)

## Setup

- **Clips:** 48 WAV files made with the two Windows text-to-speech voices (Microsoft David and Microsoft Zira) at
  rates −2, 0 and +2. Words: "Nexus", "Hey Nexus", "Next", "Texas", "Lexus", "Necklace", "Hello there",
  "Play music". All are 16 kHz mono.
- **Features:** each clip runs through the real NEXUS wake engine (same high-pass filter, gain and models as live),
  with 0.5 s of silence before and 0.25 s after. The 16 × 96 window the classifier scored highest is kept. Done by the
  test `local_take_probe`, which dumps the windows as JSON.
- **Analysis:** [probe_take_distance.py](probe_take_distance.py). DTW with each frame distance, comparing each clip
  with every *other* "Nexus" or "Hey Nexus" take.

These are synthetic voices, not people. The numbers show the shape of the problem, not field accuracy.

## Wake model scores (stage 1)

All real calls scored 0.92-0.997. Some other words also scored high: Texas (David, slow) 0.904, Necklace (David,
slow) 0.708, Lexus (Zira, slow) 0.691. That is exactly the kind of candidate the second check has to reject.

## Result 1: raw features make every word look alike

| Way of comparing | Worst real call | Closest other word | Separated? |
| --- | --- | --- | --- |
| cosine, raw windows | 0.033 | 0.012 (Necklace) | no |
| cosine, global mean removed | 0.085 | 0.022 (Necklace) | no |
| cosine, each window's mean removed | 0.121 | 0.069 (Texas) | no |
| cosine, each window z-scored per number | 0.153 | 0.085 (Texas) | no |
| last 8 frames only | 0.336 | 0.058 (Necklace) | no |
| Euclidean, mean removed | 29.3 | 9.4 (Necklace) | no |

Here both voices' calls are the takes, which is harder than real use.

## Result 2: one voice as the "owner" (leave one out)

This is the realistic case: the takes are one person's.

| Owner | Comparison | Owner's worst call | Other words closer than that |
| --- | --- | --- | --- |
| David | raw | 0.031 | 15 of 36 |
| David | window mean removed | 0.112 | 3 of 36 |
| David | z-scored | 0.133 | 3 of 36 (Texas, Necklace × 2, same voice) |
| Zira | raw | 0.033 | 2 of 36 |
| Zira | window mean removed | 0.121 | 1 of 36 |
| Zira | z-scored | 0.153 | **0 of 36** |

## Result 3: cut-offs relative to the takes' spread

The *spread* of the takes is, for each take, the distance to its nearest other take, then the largest of those.
Dividing by it makes "how close" mean the same for every voice and microphone.

| Owner | Spread | Other words, ratio | Other voice's real calls, ratio |
| --- | --- | --- | --- |
| David | 0.133 | 0.64-2.4+ (half ≥ 2.42; 23 of 36 ≥ 2.0) | 1.10-2.10 |
| Zira | 0.153 | 1.02-2.3+ (half ≥ 2.31; 21 of 36 ≥ 2.0) | 0.96-1.12 |

The same Rust code, with both voices as takes, gave real calls 0.50-1.15 and "Hello there" / "Play music" 2.47-3.31.

## What this changed in the design

1. **Each window is z-scored before DTW.** Without it the check cannot work at all.
2. **Cut-offs are ratios to the spread**, not fixed distances.
3. **"Wake" needs a ratio ≤ 1.0** (inside the owner's own spread), **and** a clear voice match.
4. **"Drop" needs a ratio ≥ 2.5** (above every real call measured, 2.10) **and** a clear voice mismatch.
5. **The word never decides alone.** Same-voice sound-alikes can sit inside the spread.

## Limits

- Two synthetic voices, eight words, three speeds, no room, no noise, no real microphone.
- The voice score was not measured on these clips (it was measured separately in November, see [04](04-speaker-verification.md)).
- The owner's own takes and a day of real candidates are the next measurement ([08](08-open-questions-and-next-experiments.md)).
