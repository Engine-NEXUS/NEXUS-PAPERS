# 04: Speaker verification: "is it the owner's voice?"

## Apple: Personalized Hey Siri

**"Personalized Hey Siri"**, Apple Machine Learning Journal, 2018.
<https://machinelearning.apple.com/research/personalized-hey-siri>

- Goal: a device wakes (for the most part) only when its primary user says the phrase.
- **Enrollment:** the user repeats the phrase a few times; each utterance becomes a fixed-length speaker vector.
  Later accepted calls can update the profile (implicit enrollment).
- **Scoring:** a new utterance's vector is compared with each stored vector by cosine similarity.
- Apple separates *imposter accepts* (the wrong person passes the speaker check) from false triggers of the detector.
  Reverberant rooms and noisy cars are named as the hard cases.

## WeSpeaker: what NEXUS uses

**WeSpeaker: "A Research and Production Oriented Speaker Embedding Learning Toolkit"**,
<https://arxiv.org/abs/2210.17016>, code <https://github.com/wenet-e2e/wespeaker>.

- NEXUS ships the **ResNet34** model trained on VoxCeleb2 (5,994 speakers), exported to ONNX. It produces a
  256-number vector per clip. Model card: <https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM>
- Measured on the NEXUS laptop: 17 ms per clip, 0.19 s to load, 26 MB.

## What NEXUS already measured (November 2026, in the WINDOWS repo)

| Test | Equal-error rate |
| --- | --- |
| Owner vs other people saying other words | 1-6 % |
| Owner vs voices saying the same phrase | 12-49 % |

It also gets worse across sessions, rooms and microphones.

## What this means for the wake check

- The voice check is **strong against a TV, a video or room talk**: other voices, other words.
- It is **weak against another person saying "Nexus"**. That is acceptable, because the design never drops a call on
  the voice alone: the word must also be clearly wrong ([07](07-decision-table-and-shadow-rollout.md)).
- A guest's real call gets "unsure" and goes to the speech check, as today. Whether NEXUS should answer only its
  owner is an open decision for the owner ([08](08-open-questions-and-next-experiments.md)).
