# Reverse Engineering macOS Siri Voice Enrollment, Speaker Profile Training, and Continuous Adaptation

> **Date:** 2026-11-26  
> **Host OS Inspected:** macOS 27.2.1 (build `26B131`, arm64 / Apple Silicon)  
> **Scope:** Static & runtime-schema reverse engineering of Apple's Siri voice training flow across `SiriUI.framework`, `SpeakerRecognition.framework`, `CoreSpeech.framework`, `CoreSpeechFoundation.framework`, `CoreSpeechExclave.framework`, `VoiceTrigger.framework`, and resource configs, plus a verified code audit and implementation blueprint for **NEXUS** (`/macos`).  
> **Companion Papers:**  
> - Wake-word daemon & `corespeechd` entitlements: [Hey Siri Reverse Engineering (`corespeechd`)](hey-siri-reverse-engineering-rea-2026-11-06.md)  
> - Siri UI & floating overlay architecture: [Reverse Engineering macOS Siri UI & Floating Overlay Architecture](../macos-platform/01-siri-ui-reverse-engineering-and-overlay-architecture.md)

---

## Executive Summary

When macOS asks a user to read five short sentences to "Set Up Siri" (or three sentences for compact `"Siri"`), it is **not** training a neural network from scratch on device weights. Instead, Apple executes a tightly gated **enrollment, quality-assurance, multi-model embedding extraction, encrypted clip archival, and continuous implicit adaptation** pipeline:

1. **Enrollment UI (`SiriUI.framework`):** `SAEVoiceTrainingIntroController` $\rightarrow$ `SAEVoiceTrainingController` $\rightarrow$ `VTUITrainingViewController` $\rightarrow$ `SAEVoiceTrainingReadyController` guides the user through **5 phonetically varied command sentences** (3 for compact `"Siri"`), reacts in real time to mic RMS (`SUICOrbView` / `SUICIntelligentLightLayer` fed via `VTUITrainingManagerFeedLevel:`), and enforces **built-in microphone + open-lid** capture (blocking Bluetooth, AirPlay, HDMI, Car Audio, Headphones, and closed-clamshell laptops).
2. **Dual-Gate Utterance Validation (`SpeakerRecognition.framework`):** Every recorded utterance inside `CSVTUITrainingSession` / `CSVTUITrainingSessionWithPayload` must pass **both** the local wake-word spotter (`CSVTUIKeywordDetectorProtocol`) **and** live speech recognition (`SFSpeechRecognizer` / `SSRSpeechTranscriberIntf`) matched against locale-specific regexes and LME phrase lists in `regex.json` via `CSVTUIASRGrammars`. Simultaneously, `SSREnrollmentSNRCalculator` computes **word-aligned SNR** (`computeSNR(wordTimeRanges:)`) and `CSAudioZeroCounter` checks for dead/zero streams. If any gate fails, `VTUITrainingViewController` triggers `_retryInstruction` or `_displayTimeoutInstruction`.
3. **Dual-Model Speaker Verification (`SAT` + `PSR`):** Apple maintains two complementary speaker systems orchestrated by `SSRSpeakerRecognitionOrchestrator` and fused via `SSRSpeakerRecognitionScorer`:
   - **SAT (`SSRSpeakerAnalyzerSAT` / `SSRSpeakerRecognizerSAT`)** — classic speaker adaptation / scoring bound to Novauris detector state (`_novDetect`, SAT threshold `0.6` in `corespeech.json`), with separate score normalization offsets/scales for voice-trigger vs. non-voice-trigger segments.
   - **PSR (`SSRSpeakerAnalyzerPSR` / `SSRSpeakerRecognizerPSR`)** — neural speaker embedding pipeline driven by `EARSyncPSRAudioProcessor` plus pitch/filterbank features (`SSRPitchExtractor` using `pitchExtractor.json`: 16 kHz `spid.fbankwithpitch` + raw log pitch).
4. **Encrypted Raw Clip Archival & Background Retraining:** Rather than discarding enrollment audio, `SSREnrollmentDataManager` + `SSREncryptedAudioFileWriter` persist encrypted 16 kHz PCM clips alongside quality metadata (`enrollmentSNR`, `enrollmentWER`, `enrollmentSimilarityScores`, `profilePitch`) under a Keychain AES key managed by `SSRAESKeyManager`. When acoustic assets or locales update, `CSVoiceProfileRetrainManager` runs `SSRVoiceProfileRetrainerSAT` / `SSRVoiceProfileRetrainerPSR` (including Secure Enclave / Exclave variants `*SATExclave` / `*PSRExclave`) to rebuild speaker vectors offline without bothering the user to re-enroll.
5. **Continuous Implicit Training (up to 40 Utterances):** Once enrolled, `corespeech.json` sets `implicit_training_enabled = 1` and `maxEnrollmentUtterances = 40`. Only wakes passing a strict dual confidence gate (`implicitVTThreshold = 2.624` and `implicitProfileThreshold = 0.62`) are appended to the profile, while `SSRVoiceProfilePruner` curates the stored pool.

NEXUS (`/macos`) has already implemented several foundational concepts (`voice_profile.rs`, `VoiceEnrollment.tsx`, `calibrate_owner_threshold`, `verify_speaker_at_fire`, `verify_turn_audio`), **but** audit of the live codebase reveals five concrete gaps compared to Siri—most notably: dead implicit enrollment (`implicit_enroll` is `#[allow(dead_code)]`), repetitive wake-only prompts with fixed 3 s timers, zero ASR/SNR/Bluetooth-route quality gates during enrollment, no encrypted raw clip archival for future model retraining, and reliance on OWW's generic keyword embedding (`96-dim`) rather than dedicated speaker-identity embeddings + trigger/command score normalization.

---

## 1. Inspected System Binaries, Frameworks & Resource Assets

| Component | Path on Host | Role in Voice Training & Recognition |
|---|---|---|
| `SiriUI.framework` | `/System/Library/PrivateFrameworks/SiriUI.framework/Versions/A/SiriUI` | Buddy/Settings onboarding controllers (`SAEVoiceTraining*`, `VTUITrainingViewController`), `GMEnrollment*`, `VoiceTriggerUI.strings`, `SUICOrbView` |
| `SpeakerRecognition.framework` | `/System/Library/PrivateFrameworks/SpeakerRecognition.framework/Versions/A/SpeakerRecognition` | `SSRVTUITrainingManager`, `CSVTUITrainingSession*`, `CSVTUIASRGrammars`, `SSREnrollmentSNRCalculator`, `EnrollmentQualityUtils`, `SSRPitchExtractor`, `SSRVoiceProfile*`, `SSRSpeakerRecognitionOrchestrator`, `SAT`/`PSR` analyzers & retrainers |
| `CoreSpeech.framework` | `/System/Library/PrivateFrameworks/CoreSpeech.framework/Versions/A/CoreSpeech` | `corespeechd` host logic, `CSVoiceProfileRetrainManager`, `SSREncryptedAudioFileWriter`, `CSBuiltInVoiceTrigger`, `macOS/corespeech.json` |
| `CoreSpeechExclave.framework` | `/System/Library/PrivateFrameworks/CoreSpeechExclave.framework/Versions/A/CoreSpeechExclave` | Secure Exclave voice trigger & retraining boundary |
| `VoiceTrigger.framework` | `/System/Library/PrivateFrameworks/VoiceTrigger.framework/Versions/A/VoiceTrigger` | `VoiceTrigger.NovDetector` |
| `regex.json` | `/System/Library/PrivateFrameworks/SpeakerRecognition.framework/Versions/A/Resources/regex.json` | Per-locale ASR validation regexes, garbage strippers, and LME phrase sets |
| `pitchExtractor.json` | `/System/Library/PrivateFrameworks/SpeakerRecognition.framework/Versions/A/Resources/pitchExtractor.json` | Filterbank + log-pitch extraction config (`16000` Hz, `ENU54`, `qsr-ACCENTID-1.0`) |
| `VoiceTriggerUI.strings` | `/System/Library/PrivateFrameworks/SiriUI.framework/Versions/A/Resources/en.lproj/VoiceTriggerUI.strings` | Enrollment prompts, hardware error alerts, retry & timeout copy |
| Training Audio Cues | `/System/Library/PrivateFrameworks/SpeakerRecognition.framework/Versions/A/Resources/VoiceTriggerTraining_FX_[0..5].caf` | Progressive earcons per enrollment stage |

---

## 2. Why Siri Asks for 5 Varied Sentences (UI & Prompt Architecture)

### 2.1 View Controller Hierarchy (`SiriUI.framework`)

Mac onboarding and System Settings host the voice enrollment wizard inside a four-screen `OBTemplateContainerViewController` / `NSViewController` flow:

```
SAEVoiceTrainingIntroController (OBTemplateContainerViewController)
  ├── LoopedVideoPlayerView + appearance KVO
  └── Clamshell check: clamshellModeExited / clamshellModeWithoutRemoteDarwinForTraining
         │
         ▼
SAEVoiceTrainingController (OBTemplateContainerViewController)
  └── embeds VTUITrainingViewController (NSViewController)
        ├── VTUITrainingViewController delegates to SiriUI.GMEnrollmentViewController / GMEnrollmentViewModel
        ├── _orbView (SUICOrbView) + _lightLayer (SUICIntelligentLightLayer)
        ├── _burstView (SiriUICAPackageView)
        ├── _instructionPagedLabel (VTUIPagedLabel — animated dual NSTextField slide transitions)
        ├── _tickMark (VTUITickMarkView — _checkMaskLayer / _xMaskLayer)
        ├── _scdaCoordinator (SCDACoordinator — aborts if another nearby Apple device wins Myriad election)
        └── _trainingManager (SSRVTUITrainingManager)
               │
               ▼
SAEVoiceTrainingReadyController (OBTemplateContainerViewController)
  └── showCompactTriggerDisclosure + LoopedVideoPlayerView
```

Observed UI feedback mechanisms inside `VTUITrainingViewController`:
- **Live RMS reactive orb:** `SSRVTUITrainingManager` maintains `_rms` (`float`) and invokes `VTUITrainingManagerFeedLevel:` so `_orbView` / `_lightLayer` animates directly with microphone energy.
- **Sliding instruction pagination (`VTUIPagedLabel`):** `_preludeLabel` displays `"Say"` (`TEXT_LABEL_SAY`) on utterances 1–4 and `"And finally, say"` (`TEXT_LABEL_SAY_LAST`) on utterance 5 (`_slideInText:prelude:afterDelay:completion:`), cleanly sliding old text out via layout constraints.
- **Stage earcons (`_playSoundForStage:afterDelay:previousTrainingSucceeded:`):** Plays `VoiceTriggerTraining_FX_0.caf` through `VoiceTriggerTraining_FX_5.caf` so the user gets immediate auditory confirmation of completion or retry without needing to watch the screen closely.
- **Retry & failure counters:** Tracks separate recovery counters (`_retries`, `_badMicRetryCount`, `_AVVCRetryCount`, `_timeoutRetryCount`) plus `_retryInstruction`, `_displayTimeoutInstruction`, and `abortTraining` / `cancelTraining`.

### 2.2 The 5 Enrollment Phrases (`VoiceTriggerUI.strings`)

From `/System/Library/PrivateFrameworks/SiriUI.framework/Versions/A/Resources/en.lproj/VoiceTriggerUI.strings`:

| Mode | Utterance | Exact Prompt String |
|---|---|---|
| Full (`"Hey Siri"`) | `TRAINING_PHRASE_UTT1` | `"%TRIGGER_PHRASE%, how’s the weather?"` |
| Full (`"Hey Siri"`) | `TRAINING_PHRASE_UTT2` | `"%TRIGGER_PHRASE%, send a message."` |
| Full (`"Hey Siri"`) | `TRAINING_PHRASE_UTT3` | `"%TRIGGER_PHRASE%, set a timer for three minutes."` |
| Full (`"Hey Siri"`) | `TRAINING_PHRASE_UTT4` | `"%TRIGGER_PHRASE%, get directions home."` |
| Full (`"Hey Siri"`) | `TRAINING_PHRASE_UTT5` | `"%TRIGGER_PHRASE%, play some music."` |
| Compact (`"Siri"`) | `COMPACT_TRAINING_PHRASE_UTT1` | `"%COMPACT_TRIGGER_PHRASE%, how’s the weather?"` |
| Compact (`"Siri"`) | `COMPACT_TRAINING_PHRASE_UTT3` | `"%COMPACT_TRIGGER_PHRASE%, set a timer for three minutes."` |
| Compact (`"Siri"`) | `COMPACT_TRAINING_PHRASE_UTT5` | `"%COMPACT_TRIGGER_PHRASE%, play some music."` |

**Why varied command tails matter:**
1. **Trigger coarticulation & endpointing:** Speaking `"Hey Siri"` followed immediately by a natural command exercises the real vowel-consonant boundary and prevents users from speaking isolated theatrical syllables that never occur in real usage.
2. **Richer phonetic coverage:** 5 distinct clauses supply broader vowel formants, fricatives, nasals, and pitch contours for both acoustic KWS confirmation and speaker embedding extraction than repeating the wake word alone.
3. **Closed-set ASR verification:** Knowing the target sentence lets Siri verify **both** what was said (via `CSVTUIASRGrammars`) and exact **word boundaries** (`WordTimeRange`) for computing true speech-to-noise SNR.

### 2.3 Hardware Route & Environment Enforcements

Before accepting audio, Siri explicitly blocks degraded capture paths:
- **Built-in microphone requirement (`_showBadMicAlertWithCompletion:`):** Rejects non-built-in routes with `ALERT_TITLE_BAD_MIC` (`"Disconnect %@ to Set Up Siri"`) and `ALERT_MAIN_BAD_MIC` (`"Siri uses the built-in microphone to learn how to recognize your voice"`). Explicit blocked device types in `VoiceTriggerUI.strings`:
  - `ALERT_AIRPLAY_BAD_MIC` (`"AirPlay"`)
  - `ALERT_BLUETOOTH_BAD_MIC` (`"Bluetooth Device"`) — avoids 8 kHz / 16 kHz SCO bandwidth-compressed hands-free profile mics corrupting enrollment templates
  - `ALERT_CARAUDIO_BAD_MIC` (`"Car Audio"`)
  - `ALERT_HDMI_BAD_MIC` (`"HDMI"`)
  - `ALERT_HEADPHONE_BAD_MIC` (`"Headphones"`)
- **Clamshell display check (`CLAMSHELL_MODE_ERROR_MESSAGE`):** Blocks enrollment when the MacBook lid is closed unless paired with an external Apple display (`remoteDarwinDeviceIdentifiersForTraining`).
- **Multi-device contention guard (`SCDACoordinator`):** Runs Siri Context/Device Arbitration so a nearby iPhone or HomePod doesn't hijack or interfere with the enrollment utterance.

---

## 3. Under the Hood: Enrollment Validation & Quality Pipeline

Inside `SpeakerRecognition.framework`, `SSRVTUITrainingManager` creates one `CSVTUITrainingSession` (or `CSVTUITrainingSessionWithPayload`) per prompted utterance (`_sessionNumber`, `_utteranceId`, `_mhUUID`, `_vtAssetConfigVersion`), optionally over XPC (`_shouldTrainViaXPC` $\rightarrow$ `SSRVTUITrainingServiceClient` / `_SSRVTUITrainingServiceName`).

```
Mic Audio (16 kHz) ──▶ CSAudioZeroCounter (dead/all-zero buffer check)
        │
        ├──▶ CSVTUIEndpointAnalyzer + _masterTimer (timeout / speech-start detection)
        │
        ├──▶ CSVTUIKeywordDetectorProtocol (checks wake trigger fired; _didFirstPassTrigger)
        │
        ├──▶ SFSpeechRecognizer / SSRSpeechTranscriberIntf (live on-device ASR + WordTimeRange)
        │         └──▶ CSVTUIASRGrammars (regex.json pattern match + leading/trailing strip)
        │
        └──▶ SSREnrollmentSNRCalculator.computeSNR(wordTimeRanges:)
                  └──▶ CSVTUITrainingResult (sessionId, sessionStatus, audioStatus)
```

### 3.1 ASR Grammar Verification (`CSVTUIASRGrammars` + `regex.json`)

From `/System/Library/PrivateFrameworks/SpeakerRecognition.framework/Versions/A/Resources/regex.json`, each locale defines `regex`, `lme` (Language Model Examples for speech recognition biasing), `leading_garbage`, and `trailing_garbage`. For `en-US` verbatim:

```json
{
  "regex": [
    "(?:how is |how's )(?:the )?(?:weather|whether)",
    "(?:send |sent )(?:a )?message",
    "(?:set )(?:a )?(?:timer )(?:for )?(?:three |free )minutes",
    "(?:get )(?:directions )home",
    "(?:play )(?:some )?music"
  ],
  "leading_garbage": "^(please|hey siri|hi siri|siri please|siri|I want to|Can you|Can you please|I'd like)\\s+",
  "trailing_garbage": " (please|siri)$",
  "lme": [
    "how's the weather",
    "send a message",
    "set a timer for three minutes",
    "get directions home",
    "play some music"
  ]
}
```

Notice the acoustic-confusion tolerance (`weather|whether`, `send |sent `, `three |free `) paired with `leading_garbage` stripping: Siri ensures the user spoke the prompted phrase rather than TV chatter, coughs, or mismatched phrases, without unfairly rejecting minor homophone ASR slips.

### 3.2 Word-Aligned SNR & Enrollment Quality Metrics

Demangled Swift symbols in `SpeakerRecognition` reveal exact enrollment failure modes and health scoring:
- **`SSREnrollmentSNRCalculator`**:
  - Fields: `cropNoiseRatio`, `samplesPerFrame`, `sampleRate`, `samples`, `frameEnergies`, `samplesConsumed`.
  - Method: `computeSNR(wordTimeRanges: [SpeakerRecognition.WordTimeRange]) -> Swift.Float?` — uses the ASR timestamps of the spoken words to separate **speech frames** vs. **surrounding noise frames**, computing an accurate per-utterance SNR rather than a naive global RMS check.
- **`SpeakerRecognition.EnrollmentError`** cases:
  - `audioFormatError`, `noAudioData`, `urlNotFound`, `noTranscription`, `unsupportedLocale`, `assetsNotAvailable`, `finalResultNotFound`, `werCalculationFailed`, `invalidReferenceStrings`, `audioBufferCreationFailed`.
- **`SpeakerRecognition.EnrollmentQualityProblem`** cases (returned in `ProfileHealthResult.qualityProblems` via `EnrollmentQualityUtils.evaluateProfileHealth(locale:)` and `evaluateProfileHealthPerUtterance(locale:)`):
  - `lowSNR`
  - `highWER`
  - `lowSpeakerSimilarity`
- **`SSREnrollmentQualityMetrics`**: stores `utterancePath`, `snr` (`double`), `wer` (`double`), `inSpeakerSimilarityScore` (`float`), which `SSRVoiceProfile` tracks via `enrollmentSNR`, `enrollmentWER`, and `enrollmentSimilarityScores`.

### 3.3 Pitch & Acoustic Feature Extraction (`SSRPitchExtractor`)

From `/System/Library/PrivateFrameworks/SpeakerRecognition.framework/Versions/A/Resources/pitchExtractor.json` and `SSRPitchExtractor`:
- Runs `EARAudioResultsGenerator` at `sampling-rates: [16000]` with `phoneset-version: "ENU54"` and `acoustic-profile-version: "qsr-ACCENTID-1.0"`.
- Filterbank config `spid.fbankwithpitch`: `dither: 0.0`, `remove-dc-offset: "false"`, `normalization-right-context: 10`, `add-raw-log-pitch: "true"`, `add-delta-pitch: "false"`, `add-delta2-pitch: "false"`, `add-normalized-log-pitch: "false"`.
- Extracts voicing-weighted fundamental pitch (`_getPitchHzFromRawData:`, `_getVoicingProbFromRawData:`, `_getVoicingWeightedPitchForResultMatrix:`) and persists `profilePitch` on `SSRVoiceProfile`.

---

## 4. Dual-Model Speaker Verification & Continuous Adaptation (`SAT` + `PSR`)

### 4.1 Verified Thresholds & Policy (`macOS/corespeech.json`)

From `/System/Library/PrivateFrameworks/CoreSpeech.framework/Versions/A/Resources/macOS/corespeech.json`:

```json
"speakerRecognition": {
    "combinationWeight": 1.0,
    "implicitProfileThreshold": 0.62,
    "implicitVTThreshold": 2.624,
    "implicit_training_enabled": 1,
    "maxEnrollmentUtterances": 40,
    "pruningPSRThreshold": 0,
    "satThreshold": 0.6,
    "useSpeakerRecognitionAsset": 1
},
"voiceTriggerFirstPass": {
    "configFileNDAPI": "config_1st.txt",
    "threshold": 1.713
},
"voiceTriggerSecondPass": {
    "2ndChanceThreshold": 2.624,
    "configFileNDAPI": "config.txt",
    "loggingThreshold": 1.635,
    "phsRejectLoggingThreshold": 0.59,
    "threshold": 2.624
}
```

### 4.2 Dual-Recognizer Fusion (`SSRSpeakerRecognitionOrchestrator`)

At wake and command verification time, `SSRSpeakerRecognitionOrchestrator` feeds incoming audio through VAD (`SSRVoiceActivityDetector`) into two parallel analyzers:
1. **`_satRecognizer` (`SSRSpeakerAnalyzerSAT` / `SSRSpeakerRecognizerSAT`):** Wraps Novauris `_novDetect` scorers (`satScorers`, threshold `satThreshold = 0.6`).
2. **`_psrRecognizer` (`SSRSpeakerAnalyzerPSR` / `SSRSpeakerRecognizerPSR`):** Wraps `EARSyncPSRAudioProcessor`, producing fixed speaker embedding vectors (`psrAudioProcessor:finishedWithFinalSpeakerVector:speakerVectorSize:processedAudioDurationMs:`) scored against enrolled profile vectors (`psrScorers`).
3. **`SSRSpeakerRecognitionScorer` score normalization:** Maintains separate linear calibration parameters depending on whether the audio segment came from the wake trigger phrase or free-form command speech (`_satScoreVTOffset`, `_satScoreVTScale`, `_satScoreNonVTOffset`, `_satScoreNonVTScale`, `_satLogitFloorScore`, `_satLogitCeilScore`, `normalizedScoreFromRawScore:forScoreType:`).
4. **Score Combination:** `orchestratorScoresWithPSRScores:withSATScores:withSegmentStartTime:` produces `combinedScores` weighted by `combinationWeight`.

### 4.3 Encrypted Raw Audio Storage, Implicit Growth, Retraining & Pruning

This is the key lifecycle loop that makes Siri stay accurate over months and OS upgrades:

```
  [Explicit Enrollment: 3 or 5 phrases]
                  │
                  ▼
  SSREnrollmentDataManager + SSREncryptedAudioFileWriter
    (encrypted via Keychain AES key from SSRAESKeyManager)
                  │
                  ├──▶ Extract initial SAT + PSR vectors ──▶ SSRVoiceProfileStore
                  │
  [Runtime Wake Triggers]
                  │
                  ├── High-confidence check:
                  │     VT score >= implicitVTThreshold (2.624)
                  │     AND speaker score >= implicitProfileThreshold (0.62)
                  │     ──▶ Save as implicit SSREnrollmentUtterance (up to maxEnrollmentUtterances = 40)
                  │     ──▶ SSRVoiceProfilePruner prunes low-value vectors
                  │
  [OS / Asset / Model Update]
                  │
                  ▼
  CSVoiceProfileRetrainManager
    ──▶ SSRVoiceProfileRetrainerSAT / PSR (+ *Exclave)
    ──▶ Replays encrypted stored WAVs against new model weights ──▶ Rebuilds vectors silently!
```

Supporting evidence observed verbatim in `SpeakerRecognition.framework`:
- **AES Keychain protection (`SSRAESKeyManager`):** `generateIfNecessaryVoiceTriggerProfilesAESKey`, `getVoiceTriggerProfilesAESKey`, `getAESKeyFromKeychainWithApplicationTag:keyLabel:`.
- **Encrypted audio writer (`SSREncryptedAudioFileWriter`):** `initWithFileUrl:sampleByteDepth:`, `addSamples:numSamples:`, `endAudio`.
- **Explicit vs. implicit provenance (`SSREnrollmentUtterance` & `SSREnrollmentDataManager`):** Tracks `isExplicit`, `triggerPhrase`, `approximateGenerationDate`, `productVersion`, `productType` via `saveRawUtteranceAndMetadata:withMetadata:atDirectory:isExplicitEnrollment:`.
- **Offline retraining (`SSRVoiceProfileRetrainerSAT`, `SSRVoiceProfileRetrainerPSR`, `*Exclave`):** Re-processes saved enrollment audio (`_processAudioFile:withSATProcessor:`, `needsRetrainingWithAudioFiles:`, `resetModelForRetraining`, `_maximumSpeakerVectors`, `purgeConfusionInformationWithPolicy:`).
- **Curated pruning (`SSRVoiceProfilePruner` + `pruningPSRThreshold`):** Prunes redundant/weak utterances (`pruneVoiceProfile:forSpIdType:withAsset:`) within the 40-utterance ceiling.

---

## 5. NEXUS (`/macos`) Current State & Gap Analysis

### 5.1 What NEXUS Already Implements (Verified in Source)

Inspection of `macos/src-tauri/src/voice_profile.rs`, `macos/src-tauri/src/wakeword_oww.rs`, `macos/src-tauri/src/commands.rs`, `macos/frontend/src/setup/VoiceEnrollment.tsx`, and `macos/frontend/src/setup/enrollmentSession.ts` shows significant progress beyond the Nov 6 baseline:

| Feature | Current NEXUS Implementation | Source Evidence |
|---|---|---|
| Enrollment wizard | 10 clips (`5` enrollment + `5` held-out calibration), 3 s per clip (`1–5s` validated in Rust), 3-2-1 countdown, clips 8–10 prompt `"from a different distance"` | `VoiceEnrollment.tsx:22-167,254`; `enrollmentSession.ts:46-49`; `commands.rs:489-502` |
| Auto threshold calibration | `calibrate_owner_threshold`: scores held-out clips against 5 enrolled embeddings; requires `min_owner >= 0.50` (`DEFAULT_THRESHOLD + 0.05`); sets `threshold = (min_owner - 0.05).clamp(0.45, 0.95)` | `voice_profile.rs:331-346`; `commands.rs:517` |
| Consistent windowing & pooling | Both enrollment and live checks extract the peak-energy 1.28 s window (`speaker_audio_window`: `16 * 1280` samples) and mean-pool 16 $\times$ 96 OWW `AudioFeatures` frames (`pool_speaker_frames`) | `voice_profile.rs:355-386`; `wakeword_oww.rs:4456-4484` |
| Encrypted persistence | `voice_profile.json` sealed via `memcore::crypto` using persistent OS Keychain key (`"com.nexus.assistant"`, `"voice_profile_data_key_v1"`) | `voice_profile.rs:41-71,161-214` |
| Runtime wake + turn gating | `verify_speaker_at_fire` gates neural wake triggers when Voice Lock is on; `owner_fast_path` (`OWNER_FAST_PATH_SIM = 0.90`, `OWNER_FAST_PATH_PROB = 0.70`) skips cloud STT check; `verify_turn_audio` classifies turns into `TurnOwnership::{Verified, Uncertain, Rejected, Unenrolled}` (`TURN_REVIEW_MARGIN = 0.10`) before cloud STT | `wakeword_oww.rs:4090-4135,4264-4304,4496-4584,4727-4731` |
| Ambient calibration | `AcousticProfile` measures room noise floor, fan rumble Hz, HPF cutoff, and pre-gain per audio device | `acoustic_profile.rs:11-60` |

### 5.2 Concrete Gaps vs. Siri's Architecture

| Area | Siri Architecture | Current NEXUS Gap | Impact |
|---|---|---|---|
| **1. Prompts & Capture Mechanics** | 5 varied trigger+command sentences, VAD/KWS endpointer, live RMS orb animation, per-phrase instant retry | Repetitive wake-only strings (`"Nexus"`, `"Hey Nexus"`, `"OK Nexus"`) inside blind fixed 3 s timers (`ScriptProcessorNode` + `setTimeout(3000)`) | Users get cut off mid-word or finish with 2 s of silence; limited phonetic variety (no diverse vowels/consonants after wake word) |
| **2. Enrollment Quality Gates** | ASR + `regex.json` transcript verification + word-aligned `SSREnrollmentSNRCalculator` + `CSAudioZeroCounter` + `EnrollmentQualityProblem::{lowSNR, highWER, lowSpeakerSimilarity}` | Rust only checks length `16_000..=80_000`, `sample.abs() <= 1.0`, `best_energy > 0.0`, and held-out consistency after all 10 clips finish | Background TV, coughs, or empty room hum can enroll if consistent (`>= 0.50`), and failed clips force restarting all 10 clips instead of retrying 1 |
| **3. Mic Route Guard** | Explicitly blocks Bluetooth (`SCO` / AirPods HFP), AirPlay, HDMI, Headphones, Car Audio, and closed clamshell | Browser `getUserMedia` captures whatever default CoreAudio input is active (including compressed Bluetooth HFP) | Enrolling over Bluetooth HFP and running daily on MacBook array mics (or vice versa) causes sharp cosine similarity mismatch |
| **4. Implicit Enrollment (`40` vectors)** | `implicit_training_enabled = 1`, `maxEnrollmentUtterances = 40`, dual high-confidence gate (`implicitVTThreshold = 2.624` + `implicitProfileThreshold = 0.62`), `SSRVoiceProfilePruner` | `VoiceProfile::add_embedding` (`MAX_ENROLLMENT_VECTORS = 40`) and `SpeakerVerifier::implicit_enroll` exist in `voice_profile.rs:219,503` but are **`#[allow(dead_code)]` and never called** | Voice profile stays frozen on 5 enrollment clips forever; does not adapt to seasonal voice changes, room acoustics, or mic aging |
| **5. Raw Clip Retention & Retraining** | `SSREncryptedAudioFileWriter` + `CSVoiceProfileRetrainManager` re-extract vectors when speaker model changes | Only 96-dim float vectors are saved in `voice_profile.json`; raw PCM enrollment clips are discarded immediately | Upgrading from OWW `embedding_model.onnx` to a real speaker encoder breaks all existing user profiles |
| **6. Speaker Encoder Specificity** | Dedicated `PSR` (`EARSyncPSRAudioProcessor`) + `SAT` + VT vs. non-VT logit normalization (`SSRSpeakerRecognitionScorer`) | Reuses OWW `embedding_model.onnx` (trained for generic speech commands/KWS frames, not speaker verification) for both 1.28 s wakes and full multi-second STT turns | Lower impostor/TV separation than dedicated speaker embeddings (`ECAPA-TDNN` / `WeSpeaker` / `CAM++`); triggers `owner_fast_path` requiring a tight `0.90` ceiling |
| **7. Dynamic Wake Variants** | Captured from locale/ASR grammars | Hardcodes `vec!["nexus", "hey nexus", "ok nexus"]` in OWW `enroll_voice` (`commands.rs:522`), ignoring `transcribe_enrollment_clips` | Personalized pronunciation variants aren't fed back into Stage-2 transcript verification |

---

## 6. NEXUS Implementation Blueprint

All recommendations below map cleanly onto existing `/Users/prem22k/Desktop/NEXUS/macos` modules without disrupting offline privacy or Voice Lock fail-closed semantics.

### Step 1 — Upgrade the Enrollment Wizard (`VoiceEnrollment.tsx` + `enrollmentSession.ts`)

1. **Switch from blind 3 s timers to Rust-side VAD/endpointer capture** (capturing directly via `cpal` 16 kHz rather than WebAudio `ScriptProcessorNode` so enrollment shares the exact DSP / mic path as runtime KWS and avoids CoreAudio vs. WebAudio gain discrepancy).
2. **Adopt 5 varied trigger+command prompts + 3 held-out calibration phrases** covering phones, fricatives, nasals, and pitch shifts:
   - `"Nexus, how's the weather today?"`
   - `"Hey Nexus, send a quick message."`
   - `"OK Nexus, set a timer for three minutes."`
   - `"Hey Nexus, check my notifications."`
   - `"Nexus, play some music please."`
   - Plus 3 held-out calibration prompts spoken slightly farther back or at normal conversational volume.
3. **Stream live RMS telemetry** from Rust to the orb/progress UI (mirroring `VTUITrainingManagerFeedLevel:`) so the user sees immediate visual confirmation that the mic is hearing them cleanly.
4. **Pre-flight Mic Route Guard:** Query CoreAudio transport type before step 1; if default input is Bluetooth HFP/SCO or virtual/AirPlay, warn the user to switch to the built-in mic (or explicitly confirm enrolling an external headset as a separate device profile).

### Step 2 — Per-Utterance Quality & Transcript Gates (`voice_profile.rs` + `commands.rs`)

Add a single-clip validation command (`validate_enrollment_clip`) before accepting each phrase in the UI:
1. **Zero/clipping/duration guard:** Non-empty speech $\ge 0.8\text{ s}$, zero-run check, peak sample $< 0.99$.
2. **Speech-to-Noise SNR gate:** Compute active-speech RMS via energy/VAD segmentation vs. leading/trailing noise-floor frames (using `AcousticProfile::measured_noise_floor_rms`), requiring $\text{SNR} \ge 10\text{ dB}$ (rejecting noisy room / TV bleed mid-wizard with an instant per-phrase `"Didn't catch that clearly — try again"` retry).
3. **Transcript gate (`regex` + homophone tolerance):** Run fast local Whisper / Groq transcript check (or KWS probability check for wake-only confirmation) against per-prompt regexes (e.g., `(?:nexus|next\s+us).*weather`) so empty room noise or unrelated speech cannot enroll. Capture recognized wake realizations into `VoiceProfile.wake_variants`.
4. **Minimum owner similarity coherence check:** Reject outliers whose leave-one-out cosine similarity to earlier enrollment clips falls below `DEFAULT_THRESHOLD` (`lowSpeakerSimilarity`) right away rather than failing silently at step 10.

### Step 3 — Dedicated Speaker Encoder + Encrypted Clip Archival (`VoiceProfile` v2)

1. **Retain encrypted raw PCM clips (`voice_clips.enc`):** Alongside `voice_profile.json`, encrypt the 5–8 clean 16 kHz PCM clips (e.g., 16-bit PCM compressed with FLAC or raw i16 sealed with the existing `voice_profile_data_key_v1` Keychain AES-GCM key via `memcore::crypto`). Total footprint for 8 clips $\times 3\text{ s} \approx 768\text{ KB}$ raw (or ~300 KB compressed).
2. **Swap / pair OWW 96-dim pooling with a dedicated ONNX speaker embedding model** (e.g., `WeSpeaker ResNet34-LM` or `ECAPA-TDNN` exported to ONNX via `tract_onnx`, outputting L2-normalized 192/256-dim speaker embeddings — small ~20–25 MB footprint, ~5–15 ms CPU inference).
3. **Lazy background retraining (`RetrainManager`):** Stamp `VoiceProfile` with `model_id` / `model_version` and separate `vt_threshold` (1.28 s wake audio) vs. `turn_threshold` (full command turn audio). Whenever NEXUS ships a better speaker model, decrypt `voice_clips.enc` in background and re-extract embeddings automatically without prompting the user.

### Step 4 — Wire Safe Continuous Implicit Enrollment (`wakeword_oww.rs` + `voice_profile.rs`)

Enable Siri's `MAX_ENROLLMENT_VECTORS = 40` adaptation loop with strict anti-poisoning guards so imposter or borderline wakes **never** enter the profile:

```rust
// Mirroring corespeech.json:
//   implicitVTThreshold = 2.624 (strictly above 2nd-pass wake threshold)
//   implicitProfileThreshold = 0.62 (high speaker margin)
//   maxEnrollmentUtterances = 40
const IMPLICIT_MIN_WAKE_PROB: f32 = 0.85;
const IMPLICIT_MIN_OWNER_MARGIN: f32 = 0.12; // above calibrated profile.threshold
```

Rules for calling `verifier.implicit_enroll(embedding)`:
1. Only when **both** stage-1 wake probability $\ge 0.85$ (or Stage-2 STT confirmed `"nexus"` verbatim) **AND** `owner_sim >= profile.threshold + 0.12` **AND** utterance SNR exceeds the ambient baseline from `AcousticProfile`.
2. Protect explicit anchor clips: keep slots `[0..5]` (the explicitly enrolled anchor vectors) immutable (`pin_explicit_anchors`), and apply FIFO replacement / diversity pruning **only** to the `[5..40]` implicit tail so gradual drift can never erase the user's original calibrated anchor voice!

### Step 5 — Multi-Frame Score Fusion & VT/Non-VT Calibration (`wakeword_oww.rs`)

Right now, `wakeword_oww.rs` uses three disconnected thresholds (`verify_speaker_at_fire >= threshold`, `owner_fast_path >= 0.90` & `prob >= 0.70`, `verify_turn_audio` `TURN_REVIEW_MARGIN = 0.10`). Borrowing Siri's `SSRSpeakerRecognitionScorer` pattern:
- **Separate length/task calibration:** Short ~1.28 s `"Nexus"` triggers (`vt_threshold`) exhibit different cosine variance than 2–6 s conversational turns (`turn_threshold`); store separate calibrated thresholds (or z-score offsets/scales) rather than applying one scalar to both.
- **Combined Confidence Gate:** Fuse KWS logit + speaker similarity (`w_vt * logit(prob) + w_spk * sim`) for borderline wake candidates (`0.30 <= prob < 0.85`), allowing high speaker-confidence triggers to rescue quiet owner speech while suppressed stranger/TV candidates still drop before hitting cloud STT.

---

## 7. Reproduction & Verification Commands

All Apple framework findings were extracted statically on host macOS `26B131` (SIP enabled, read-only inspection):

```bash
# 1. Inspect CoreSpeech & SpeakerRecognition configs (read-only)
cat /System/Library/PrivateFrameworks/CoreSpeech.framework/Versions/A/Resources/macOS/corespeech.json
cat /System/Library/PrivateFrameworks/SpeakerRecognition.framework/Versions/A/Resources/pitchExtractor.json
plutil -p /System/Library/PrivateFrameworks/SiriUI.framework/Versions/A/Resources/en.lproj/VoiceTriggerUI.strings

# 2. Extract regex validation grammar for en-US
python3 -c 'import json; print(json.dumps(json.load(open("/System/Library/PrivateFrameworks/SpeakerRecognition.framework/Versions/A/Resources/regex.json"))["en-US"], indent=2))'

# 3. Inspect Swift symbols & demangle quality types in SpeakerRecognition (via dyld shared cache or REA)
npx -y rea-agents@latest inspect-native-exports /System/Library/PrivateFrameworks/SpeakerRecognition.framework/Versions/A/SpeakerRecognition --format json
xcrun swift-demangle '_$s18SpeakerRecognition24EnrollmentQualityProblemO03lowA10SimilarityyA2CmFWC' \
  '_$s18SpeakerRecognition26SSREnrollmentSNRCalculatorC10computeSNR14wordTimeRangesSfSgSayAA04WordH5RangeVG_tFTj' \
  '_$s18SpeakerRecognition22EnrollmentQualityUtilsO21evaluateProfileHealth6localeAA0gH6ResultVSS_tYaKFZ'
```

---

*All Apple system inspection was static and read-only on first-party hardware for interoperability and architecture research. No system binaries were patched and SIP remained enabled.*
