# 06: Eight ways to stop depending on one cloud service

The owner's question: "how fast is Apple's response, and what methods can make us not always rely on Groq?"
Apple's second pass takes milliseconds on the device. Groq takes about 0.25-1.2 s and has a daily cap. The local
Python engine takes 2.0-2.9 s warm on this laptop.

| # | Method | Speed | Needs training or download? | Cloud? | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | Owner's takes + voice check | about 1 ms + 17 ms (measured) | no; 10 setup takes | no | **Built, in shadow.** Strong against TV and room talk, weak against another person saying "Nexus" |
| 2 | On-device open-vocabulary keyword spotter | likely tens of ms (not measured) | a few-MB model download | no | The keyword is given as text, and the model is trained by its makers on many speakers. Closest to Apple's second pass without our own training. Candidate: sherpa-onnx keyword spotting (Apache-2.0), <https://k2-fsa.github.io/sherpa/onnx/kws/index.html> |
| 3 | Small speech engine inside NEXUS, always loaded | likely 100-300 ms on 1-2 s (not measured) | model download | no | Moonshine (<https://arxiv.org/abs/2410.15608>, <https://github.com/usefulsensors/moonshine>) or Whisper tiny/base, run from Rust instead of through Python. Also helps commands while Groq is used up. About 100-200 MB memory |
| 4 | Run #3 on the Intel NPU or Arc GPU | faster than CPU, unknown | as #3 | no | Not every model runs on the NPU |
| 5 | Record at once, decide alongside | hides the check's time | no | — | **Built** (8 s buffer). A "no" drops nothing and shows nothing |
| 6 | Streaming check | answer ready as the word ends | as #2/#3 | no | Local engines stream; Groq does not |
| 7 | Another cloud as the last backup | 0.2-1 s | no | yes | Last resort only |
| 8 | Our own second-pass model, trained like Apple's | a few ms | yes: recordings and training | no | Best final result; belongs to the later data phase |

## The chosen order

1. **#5**: done.
2. **#1**: done, in shadow.
3. **#2**: measure, then add to the shadow log next to #1.
4. **#3**: replaces Groq for the "unsure" middle.
5. **Groq**: kept last, as a backup.
6. **#8**: later, when the owner starts the recording-and-training phase.

## Rules for #2 and #3

- Each is timed on this laptop first: speed, memory, and what it hears on two reference clips (a lone "Nexus", and
  room talk).
- Each model download needs the owner's approval first, with its licence recorded in `THIRD_PARTY_NOTICES.md`.
