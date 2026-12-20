# 01: The problem, from the logs

## The pipeline before this work

1. **Stage 1:** the wake model scores every 80 ms of audio. A score at or above 0.68 makes a *candidate*.
2. **Stage 2:** the candidate's last 2.5 s go to speech-to-text: Groq Whisper (1.2 s wait), or the local Moonshine
   engine if there is no key or the user chose local only.
3. **Words heard:** if the words contain the name (or a known mishearing of it), NEXUS wakes.
4. **No answer** (timeout or error): the *unchecked* rules decide, based on the score and whether the room is quiet.

## What the logs showed (one laptop, December 2026)

| Date | Symptom | Cause found |
| --- | --- | --- |
| 17 Dec, night | NEXUS woke when nobody called it | Room sounds scored 0.80-0.87. With Groq timing out, the unchecked rule fired at any score above the threshold, and "quiet room" ignored talk heard minutes earlier |
| 17 Dec | The Copilot key opened and closed a turn at once | The key arrives as two presses, 0.40-0.76 s apart |
| 17 Dec, 00:46-00:51 | Real calls timed out | Groq was refusing (429), and the local engine had been stopped while idle; a cold start takes about 4.5 s |
| 18 Dec, 17:38-17:45 | Four real calls ignored in a row | Groq had used its 100 daily requests. The local engine needed 2.5 s or was busy. Room talk heard earlier marked the room "noisy", and the rules refuse unchecked calls in a noisy room |

## What was fixed with rules first

Recorded in WINDOWS changes 256 and 257:

- A 0.90 floor for any unchecked call, and "quiet" now also means no room talk in the last 15 minutes.
- An unheard call that stands alone no longer counts as room noise.
- Saying the name again right after a near miss wakes, while Groq is used up.
- The local engine gets 2.5 s (Groq keeps 1.2 s), is kept warm while Groq refuses, and the check follows Groq
  refusing in the middle of a check.
- The microphone buffer holds 8 s, so a command said during a slow check is not cut.

## Why rules were not enough

Every rule above is a guess about whether a call is real, made *without* listening to it. The real fix is a check
that does not need the cloud and answers in milliseconds. That is what the commercial assistants do; see
[02](02-two-stage-wake-words-state-of-the-art.md).
