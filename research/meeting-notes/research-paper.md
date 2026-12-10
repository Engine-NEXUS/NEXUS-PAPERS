# Bot-free meeting notes for a local-first desktop assistant

**A design study for NEXUS** · 2026-12-11 · status: desk research; nothing built, no live measurements

> Public copy. Code and setup details are private.

## Abstract

NEXUS currently detects meetings only to stay silent. We study turning that detection into an opt-in note-taker: transcribe the meeting from the laptop's own audio, then produce a summary, decisions and action items. Following the approach of commercial note-takers that do not send a bot into the call, we propose capturing two streams — the microphone (the owner) and WASAPI loopback of the speakers (everyone else) — which separates "me" from "them" without any model. Separating the other participants requires diarization; the open pyannote *community-1* pipeline (CC-BY-4.0, CPU-capable) improves on its predecessor on most but not all published benchmarks. Cloud transcription quotas allow roughly eight hours of audio a day on Groq's documented base limits, so a local fallback is needed for long days. Consent is the main non-technical constraint. We propose phases with live gates.

## 1. Introduction

**Research questions**
* RQ1 — How do bot-free note-takers capture meeting audio, and what are the limits?
* RQ2 — How can speakers be separated on a laptop?
* RQ3 — What does transcription cost in quota and resources?
* RQ4 — What consent and legal constraints apply?

## 2. Background

NEXUS detects meetings by enumerating active microphone capture sessions (WASAPI session manager) and known meeting processes; while a meeting is active it suppresses its wake word and speech. It has cloud speech-to-text (Groq Whisper, Deepgram streaming), a local fallback (Moonshine), speaker embeddings used for owner verification, calendar access, reminders and a sealed memory store. It has no system-audio (loopback) capture.

## 3. Method

Desk research of vendor documentation, Microsoft Learn, model cards and provider rate-limit pages; verification pass on 2026-12-11; inspection of the NEXUS codebase.

## 4. Findings

### 4.1 RQ1 — Bot-free capture
Granola captures the device's microphone and system audio, so no bot joins the call; it "can't isolate audio from a single application" because it takes the combined system stream; audio is streamed to a transcription provider in real time and the company states it "doesn't record or save audio or video" [1]. Its stated reason for avoiding bots is that bots are awkward and do not work for in-person meetings; it acknowledges the trade-off that other participants are not automatically aware of the notes [2].

On Windows, WASAPI loopback lets a client "capture the audio stream that is being played by a rendering endpoint device", in shared mode only, and by default the stream is "the mix of all audio being played" [3]. Consequences: music or notification sounds during a meeting enter the transcript; if the meeting app plays to a different device than the one captured, one side is missed. Per-application loopback was not verified in this study.

### 4.2 RQ2 — Speaker separation
Two-stream capture gives owner vs others for free. For the others, pyannote *speaker-diarization-community-1* is released under CC-BY-4.0, its files are gated behind accepting conditions, and it runs on CPU by default [4]. Its model card claims it is "much better" than speaker-diarization-3.1; the card's own DER table (no collar, overlap included) shows improvements on most sets — AMI IHM 18.8 → 17.0 %, AliMeeting 24.5 → 20.3 %, CALLHOME 28.5 → 26.7 % — no change on VoxConverse (11.2 %), and a regression on REPERE (7.9 → 8.9 %) [4]. No CPU speed is published, so cost on the target laptop must be measured.

### 4.3 RQ3 — Cost and resources
Groq's rate-limit page lists whisper-large-v3-turbo at 20 requests/minute, 2,000/day, 7,200 audio-seconds/hour and 28,800/day, described as Developer-plan base limits; per-account limits may differ [5]. At 28,800 s/day, a one-hour meeting uses 12.5 % of the daily audio, shared with voice commands. The local fallback measured 2.2–2.6 s per short command on the development laptop — slow interactively but acceptable for batch transcription of 30-second chunks.

### 4.4 RQ4 — Consent
India has no specific recording statute; a participant's own recording is described as not criminal but open to civil privacy claims, privacy being a fundamental right under *Puttaswamy* (2017) [6][7]. Participants elsewhere may be under all-party-consent rules. The DPDP Act 2023's application was not covered by the sources read.

## 5. Design (proposed)

1. Meeting detected **and** notes enabled → visible "Notes on · stop" indicator.
2. Two streams → 30-second chunks → STT → timestamped segments labelled *me* / *others*. Audio kept in memory only, unless the owner opts to keep it.
3. After the meeting → summary, decisions, action items with owners, open questions → sidebar card and sealed memory; action items offered as reminders.
4. Questions over past meetings; export via the Document Studio feature.

Defaults: off; never automatic for calls marked private; an optional message the owner can paste to tell participants that AI notes are being taken.

## 6. Evaluation plan (not run)

| Phase | Scope | Gate |
|---|---|---|
| M0 | Loopback probe; CPU/RAM; echo when speakers leak into the mic | Clean two-stream capture of a real call |
| M1 | Transcript with me/others; live sidebar | 30-minute real meeting |
| M2 | Summary, decisions, action items | Owner rates 3 real meetings useful |
| M3 | Diarization of others | Correct labels on a 3-person call |
| M4 | Q&A and export | — |

## 7. Threats to validity

* Vendor documentation describes behaviour, not implementation.
* Diarization numbers come from the model's own card on public corpora, not meetings recorded on laptop microphones.
* Rate limits differ by plan and change over time.

## 8. Conclusion

Bot-free meeting notes are the most mature of the candidate features: the capture method is established, two-stream "me vs others" is free, and summaries are a standard model task. Consent and quota are the constraints to design around.

## References

1. Granola. *Transcription* (help centre). https://docs.granola.ai/help-center/taking-notes/transcription
2. Granola. *Why Granola doesn't use a bot.* https://www.granola.ai/blog/why-granola-doesnt-use-a-bot
3. Microsoft Learn. *Loopback recording.* https://learn.microsoft.com/en-us/windows/win32/coreaudio/loopback-recording
4. pyannote. *speaker-diarization-community-1* model card. https://huggingface.co/pyannote/speaker-diarization-community-1
5. Groq. *Rate limits.* https://console.groq.com/docs/rate-limits
6. Wikipedia. *Telephone call recording laws.* https://en.wikipedia.org/wiki/Telephone_call_recording_laws
7. B. Chugh, V. Jain. *Phone-tapping and recording of a phone conversation by a private party.* LiveLaw, 2018. https://www.livelaw.in/phone-tapping-and-recording-of-a-phone-conversation-by-a-private-party-issues-relating-to-legality-and-admissibility
