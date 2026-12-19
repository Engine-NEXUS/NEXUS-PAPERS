# 02: Two-stage wake words, the state of the art

All three large assistants use a small detector that is always on, and a second, stronger check only when the first
one fires. They differ in where the second check runs and what it looks at.

## Apple: Hey Siri

**"Hey Siri: An On-device DNN-powered Voice Trigger for Apple's Personal Assistant"**, Apple Machine Learning
Journal, 2017. <https://machinelearning.apple.com/research/hey-siri>

- A very small acoustic model (a DNN) runs all the time and listens only for the trigger phrase.
- **Two-pass detection.** The first detector is small and cheap; a larger one confirms. The article's section
  "Responsiveness and Power: Two Pass Detection" describes a 5-layer × 32-unit first detector and a 5-layer ×
  192-unit second detector, plus a lower second threshold so that a near miss can be looked at again.
- On Apple Watch the detector runs only after the wrist is raised, which saves power and false triggers.

**Later voice trigger work**, Apple ML Research: <https://machinelearning.apple.com/research/voice-trigger>

- A streaming first stage runs on the Always On Processor, then a higher-precision checker on the main processor,
  then a check that the whole utterance was meant for Siri.

**Takeaway for NEXUS:** the second check happens **on the device, in milliseconds**. It is not a speech-to-text call.

## Google: cascade keyword spotting

**"A Cascade Architecture for Keyword Spotting on Mobile Devices"**, A. Gruenstein, R. Alvarez, C. Thornton,
M. Ghodrat (Google), NIPS 2017 workshop. <https://arxiv.org/abs/1712.03603>,
<https://research.google/pubs/a-cascade-architecture-for-keyword-spotting-on-mobile-devices/>

- The first stage is very small (a 13 kB model in the paper) and runs on a low-power DSP. It buffers enough audio to
  hold the keyword, and on a detection hands that buffer to a larger, more accurate second stage.
- The first stage can be tuned to wake the second only a handful of times an hour, even under continuous speech.

**Related:** T. Sainath, C. Parada, "Convolutional Neural Networks for Small-footprint Keyword Spotting",
Interspeech 2015.

**Takeaway for NEXUS:** buffer first and decide second, which is what our 8 s buffer now does (change 257). And the
second stage is a model, not a transcript.

## Amazon: Alexa with cloud verification

**Amazon developer documentation: cloud-based wake word verification.**
<https://developer.amazon.com/docs/alexa-voice-service/enable-cloud-based-wake-word-verification.html>

- The device's wake word engine makes the first decision; a cloud service checks the audio. On a false wake, the
  cloud tells the device to stop capture.
- It is meant to catch sound-alikes and media mentions of the name (for example, "Alexa" in an advertisement).

**"Building a Robust Word-Level Wakeword Verification Network"**, Amazon Science:
<https://cdn.amazon.science/ba/c5/bd48ce11445ba0368d2d9191600d/building-a-robust-word-level-wakeword-verification-network.pdf>

- A convolutional recurrent attention model for the verification stage.

**Third-party analysis of accidental triggers** in commercial assistants, covering cloud verification and acoustic
fingerprints: L. Schönherr et al., <https://arxiv.org/abs/2008.00508>

**Takeaway for NEXUS:** a cloud check is a valid design, but Amazon owns its cloud. NEXUS borrowed a free tier with a
daily cap, so the cloud cannot be the only check.

## What NEXUS had, by comparison

| | Apple | Google | Amazon | NEXUS before | NEXUS now |
| --- | --- | --- | --- | --- | --- |
| First stage on the device | yes | yes | yes | yes (openWakeWord architecture) | yes |
| Second stage | on-device model | on-device model | cloud model | cloud speech-to-text, or a 2-3 s local engine | on-device take match + voice check (shadow), then speech-to-text |
| Speaker check | yes (Personalized Hey Siri) | Voice Match | Voice ID | built (Voice Lock), not used for waking | used in the on-device check |
| Works when the cloud quota is gone | yes | yes | no | badly | yes, once switched on |
