# Phone calls on the desktop: can a voice assistant announce, answer and screen calls relayed by Phone Link?

**A feasibility study for NEXUS** · 2026-12-11 · status: desk research; nothing built, no live measurements

> Public copy. Code and setup details are private.

## Abstract

Many Windows users link an Android phone through Microsoft Phone Link, so calls ring on the laptop. We study whether a desktop voice assistant (NEXUS) can (a) announce who is calling, (b) answer or decline by voice, and (c) screen unknown callers. We find no supported path: Microsoft staff state that no Phone Link API exists, and the Windows call-control API does not document control of relayed calls. Reading the incoming-call notification is possible in principle through `UserNotificationListener`, with user consent, but requires a manifest capability whose use by an unpackaged desktop app is unverified. Pressing the notification's buttons through UI Automation would work but is unsupported and fragile. On the phone, Android's `CallScreeningService` can block, reject or silence calls from unknown numbers within a 5-second window, but cannot answer or converse. Indian law has no specific statute on call recording, so an assistant that talks to or transcribes callers raises civil-privacy questions. We recommend a staged approach: announce first, voice answer only after a probe proves the UI path, and no AI conversation with callers without a legal review.

## 1. Introduction

NEXUS already stays silent while another application uses the microphone (meeting detection), pauses media while it speaks, and has a policy for when it may speak unprompted. A call relayed by Phone Link is a natural extension: the assistant could say "Your sister is calling", answer on "pick up", and keep spam away.

**Research questions**
* RQ1 — Is there a supported API to observe or control Phone Link calls?
* RQ2 — Can the assistant at least learn that a call is ringing and from whom?
* RQ3 — What can be done on the phone side (Android)?
* RQ4 — What are the legal constraints in India for answering, recording or transcribing callers?

## 2. Background

**Phone Link** relays notifications, messages and calls from a paired phone over Bluetooth and the network; incoming calls appear as Windows notifications with Accept/Decline buttons.
**Windows notifications** can be read by a third-party app through the WinRT `UserNotificationListener` after the user grants access.
**Android telecom** exposes call screening (`CallScreeningService`) and full dialer replacement (`InCallService` with the default-dialer role).

## 3. Method

Desk research of Microsoft Learn, Microsoft Q&A, Android developer documentation, and legal commentary; a verification pass (2026-12-11) that re-read each cited page; inspection of the NEXUS codebase for related components.

## 4. Findings

### 4.1 RQ1 — No supported Phone Link API
On Microsoft Q&A a Microsoft staff member answered on 2024-04-29 that "there is no so-called Phone link APIs" [1]; a second thread asking the same has no surviving answer [2]. `Windows.ApplicationModel.Calls.PhoneCall` has `AcceptIncoming()`, `RejectIncoming()`, `Hold()` and `Mute()`, requires Windows 10.0.20348 or later and the restricted `phoneCall` capability, but its documentation does not say it can control calls relayed by Phone Link [3]. We treat control of relayed calls through it as unsupported until a probe shows otherwise.

### 4.2 RQ2 — Observing the call: notifications, with caveats
`UserNotificationListener` lets an app "access and interact with all of the user's notifications, including notifications sent by other apps", after `RequestAccessAsync` and user consent, which the user can revoke (the APIs then fail silently) [4]. It requires declaring the User Notification Listener capability in the app manifest; the documentation's steps use `Package.appxmanifest`, implying a packaged app. Whether an unpackaged Tauri application can use it (for example by registering a sparse package) is **unverified**. NEXUS has no notification reader today.

The fallback is UI Automation: read the Phone Link notification window's text and press its Accept/Decline buttons. This is how the assistant already operates other apps, but it depends on undocumented UI that Microsoft can change at any time.

### 4.3 RQ3 — Android: screening yes, conversation no
On Android 10+, `CallScreeningService.onScreenCall()` is invoked for calls from numbers **not in the user's contacts** (contacts as well only with `READ_CONTACTS`) [5][6]. The app must respond within 5 seconds of being bound — the phone does not ring until then — and may block, reject, silence, skip the call log or skip the missed-call notification. The user chooses a single app for the `ROLE_CALL_SCREENING` role [6]. Nothing in the API answers a call or plays audio to the caller; that needs a full dialer app, which is a different product.

### 4.4 RQ4 — Law (India)
India has no specific law on recording calls. A participant's own recording is described as not criminal but possibly subject to civil action; recording by a non-participant without consent is described as violating Article 21 [7]. *R.M. Malkani v. State of Maharashtra* (1973) concerns admissibility — recordings were admitted despite a Telegraph Act breach — not a consent standard [8]. *K.S. Puttaswamy v. Union of India* (2017) recognised privacy as a fundamental right emerging primarily from Article 21, which supports civil claims; commentary finds that neither the Telegraph Act nor IT Act s.66E clearly criminalises a party's own recording [9]. How the Digital Personal Data Protection Act 2023 applies to an assistant processing a caller's voice was not addressed by any source read and remains open. This is not legal advice.

## 5. Design (proposed)

| Stage | Capability | Mechanism | Gate |
|---|---|---|---|
| P0 | Probe | Read-only tool: can the app read Phone Link's call notification (listener or UIA)? What does the UIA tree expose? | Caller name logged for a real call |
| P1 | Announce | Caller → contacts and priority people → spoken line, respecting meeting/quiet policy | Announcement within 2 s |
| P2 | Answer/decline by voice | UIA button press with foreground checks; suppress wake word and pause media during the call | 10 real calls, no wrong button |
| P3 | Spam control (optional) | Android companion app with `CallScreeningService` | Separate product decision |
| — | AI converses with callers | Not planned without legal review | — |

## 6. Threats to validity

* Phone Link's UI and Windows APIs change without notice; the UIA path may break.
* The unpackaged-app question for `UserNotificationListener` is open and decisive for P1.
* Legal sources are commentary and an encyclopedia, not a legal opinion.

## 7. Conclusion

Announcing callers is likely achievable; answering by voice is possible only through fragile UI automation; AI call screening belongs on the phone and is limited to block/silence. The first step is a small probe on a real call.

## References

1. Microsoft Q&A. *Phone Link API* (staff answer 2024-04-29). https://learn.microsoft.com/en-gb/answers/questions/1301943/phone-link-api
2. Microsoft Q&A. *Windows 11 Phone Link API.* https://learn.microsoft.com/en-us/answers/questions/1186447/windows-11-phone-link-api
3. Microsoft Learn. *PhoneCall class.* https://learn.microsoft.com/en-us/uwp/api/windows.applicationmodel.calls.phonecall
4. Microsoft Learn. *Notification listener.* https://learn.microsoft.com/en-us/windows/apps/design/shell/tiles-and-notifications/notification-listener
5. Android Developers. *Screen calls.* https://developer.android.com/develop/connectivity/telecom/dialer-app/screen-calls
6. Android Developers. *CallScreeningService reference.* https://developer.android.com/reference/android/telecom/CallScreeningService
7. Wikipedia. *Telephone call recording laws* (India). https://en.wikipedia.org/wiki/Telephone_call_recording_laws
8. iPleaders. *Is call recording legal in India and admissible in courts* (2022). https://blog.ipleaders.in/is-call-recording-legal-in-india-and-admissible-in-courts/
9. B. Chugh, V. Jain. *Phone-tapping and recording of a phone conversation by a private party.* LiveLaw, 2018. https://www.livelaw.in/phone-tapping-and-recording-of-a-phone-conversation-by-a-private-party-issues-relating-to-legality-and-admissibility
