# macOS platform research — index

Research guiding the macOS build of NEXUS (`macos/`), focused on native AppKit/SwiftUI floating overlay windowing, Space/full-screen behavior, liquid glass materials, and system-assistant UI parity.

| File | What it answers |
|---|---|
| [01-siri-ui-reverse-engineering-and-overlay-architecture.md](01-siri-ui-reverse-engineering-and-overlay-architecture.md) | Complete reverse engineering of macOS Siri (`Siri.app` + `Siri AI.app` / Campo), every UI element, always-on-top Space/window mechanics, and the NEXUS macOS implementation blueprint |
| [Siri Voice Enrollment & Speaker Training RE](../wakeword/siri-voice-enrollment-and-speaker-training-re-2026-11-26.md) | Reverse engineering of macOS Siri's 5-sentence voice enrollment flow (`SiriUI`, `SpeakerRecognition`, `CoreSpeech` SAT+PSR, continuous 40-utterance adaptation) and NEXUS gap analysis |
