# Learning from activity without recording the screen: activity-aware suggestions for a desktop assistant

**A design study for NEXUS** · 2026-12-11 · status: desk research and source inspection; nothing built, no live measurements

> Public copy. Code and the owner's data are private.

## Abstract

Screen-memory products such as Microsoft Recall and screenpipe record the screen continuously so an assistant can recall and anticipate. We ask whether a desktop assistant can deliver useful proactive suggestions — "start LeetCode where you left off?", "you've been stuck on this error for twenty minutes", "your client's sheet is still not done" — from the activity metadata it already keeps, without screenshots. NEXUS already records foreground-window changes (a 7-day local ring), repeated safe command sequences, opt-in per-app time, timetable slots and a policy for when it may speak unprompted. We review the privacy designs of Recall and screenpipe, rank five suggestion types by value and risk, and propose rules (local only, explainable, mutable, rate-limited) and a phased evaluation. We also record that a "habits" module described in older project notes no longer exists, so new work must build on the current resume-point and routine components.

## 1. Introduction

**Research questions**
* RQ1 — What activity data does the assistant already collect, and with what protections?
* RQ2 — What do existing screen-memory systems collect, and what did their privacy designs learn?
* RQ3 — Which suggestions are worth making, and how should they be governed?

## 2. Method

Source inspection of the NEXUS codebase; desk research of Microsoft support and engineering material and the screenpipe README; verification pass on 2026-12-11.

## 3. Findings

### 3.1 RQ1 — Existing collection

| Component | Collected | Protections |
|---|---|---|
| Resume points | Foreground window every 30 s, one record per change, 7-day ring | Local, sealed; titles and URL host/path only; sensitive windows, lock screen and the assistant itself excluded; one switch |
| Routines | 2–4 safe commands (open app/site/music) seen in 3 sessions on 3 days → one offer a day | Commands only, never content; user names and confirms |
| Activity manager | Opt-in per-app seconds per day; separate opt-in for site domains | No titles, paths or queries |
| Timetable, briefing, offers | Slot reminders, "shall I start?" offers, boot briefing | — |
| Proactive-speech policy | When the assistant may speak unprompted (idle, breakpoints, caps, snooze) | Thresholds untested |

A "habits" component (local self-learning with user-confirmed suggestions) described in project notes from October 2026 is no longer present in the source.

### 3.2 RQ2 — Screen-memory systems

**Microsoft Recall** (preview, Copilot+ PCs only) is off unless the user opts in, processes snapshots locally with no cloud connection used to save or analyse them, requires Windows Hello to view, filters sensitive information by default, and does not store DRM content [1][2]. It was widely criticised at launch for capturing everything, prompting these changes.

**screenpipe** captures the accessibility tree first with OCR as fallback, plus transcription, keystrokes and app switches, storing them in local SQLite with full-text search and media files on disk. Its README now states a source-available commercial licence (personal non-commercial use permitted), not the MIT licence older pages report, and product analytics are on by default [3].

Lesson: most anticipatory value comes from *which* app, site or document, *when*, *for how long* and *in what order* — metadata the assistant already has. Continuous screenshots add sensitive content at high privacy cost; the assistant should look at the screen only when asked.

### 3.3 RQ3 — Suggestion types, ranked by value ÷ risk

1. **Time-of-day starters** from resume points and routines ("It's 9 — LeetCode where you left off?"). Low risk; mostly built.
2. **Stalled-task nudge**: same window for N minutes without change, with recognisable context (a terminal error, a PR) → "Want me to look?"; the screen is analysed only after yes.
3. **Open-loop reminders**: a request seen in a chat or email with no output after X hours → one reminder.
4. **Context-switch help**: switching to a repository → offer its PR list.
5. **Weekly reflection** (opt-in): time per app, streaks.

Governance rules: local only; every suggestion states its reason ("you did this on 4 of the last 5 weekdays"); spoken only when the proactive policy allows (never mid-speech or in meetings, daily cap); each type mutable by voice; a suggestion ignored three times is retired.

## 4. Evaluation plan (not run)

| Phase | Scope | Gate |
|---|---|---|
| L0 | Read-only pattern report from existing data | Owner agrees the patterns are real |
| L1 | Time-of-day starters with reason and mute | Two weeks; acceptance rate logged |
| L2 | Stalled-task and open-loop nudges | False-nudge rate under an agreed limit |
| L3 | Weekly reflection | — |

## 5. Threats to validity

* Acceptance depends heavily on timing thresholds that are not yet measured.
* A 7-day ring may be too short to find weekly patterns.
* Product claims about Recall and screenpipe are from their own documentation.

## 6. Conclusion

Useful anticipation does not require recording the screen. Building on resume points and routines, with explainable, rate-limited and mutable suggestions, keeps the privacy cost low while testing whether proactive help is actually wanted.

## References

1. Microsoft Support. *Privacy and control over your Recall experience.* https://support.microsoft.com/en-us/windows/privacy-and-control-over-your-recall-experience-d404f672-7647-41e5-886c-a3c59680af15
2. Windows Experience Blog. *Update on Recall security and privacy architecture* (2024-09-27). https://blogs.windows.com/windowsexperience/2024/09/27/update-on-recall-security-and-privacy-architecture/
3. screenpipe. *README.* https://raw.githubusercontent.com/screenpipe/screenpipe/main/README.md
