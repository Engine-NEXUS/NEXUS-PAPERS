# Understanding and actions: research with sources (December 2026)

Research date: 2026-12-23. Subject: why spoken commands in NEXUS end in the wrong text, in an explanation, or in a promise that is
not kept, and how speech, language understanding, coding agents and notifications can be built so that they do not.

The application repository (`Engine-NEXUS/NEXUS-Win`) holds the shorter documents, the plan (feature 266) and the tests. **Web
sources are listed only here.**

| # | Paper | Question |
|---|---|---|
| 01 | [Speech recognition for short commands](01-speech-recognition-for-short-commands.md) | Which engine, which hints, which fallback for Indian English? |
| 02 | [From wording to meaning](02-from-wording-to-meaning.md) | How to map many wordings to one action safely? |
| 03 | [Unattended shutdown](03-unattended-shutdown.md) | What may switch a computer off when nobody is there? |
| 04 | [Starting and following coding agents](04-coding-agents.md) | What do Claude Code, Codex and Antigravity really offer? |
| 05 | [Native notifications](05-native-notifications.md) | One interface over three systems |
| 06 | [Method and measurements](06-method-and-measurements.md) | What was run, how to repeat it, what it does not show |
| 07 | [Source list](07-sources.md) | Every address, what it was used for, how it was read |

## How evidence is marked

| Mark | Meaning |
|---|---|
| **[M]** | measured or run in this study |
| **[C]** | read in the NEXUS code, commit `3e9842b` |
| **[D]** | in the maker's own documentation, page read |
| **[S]** | seen only in a search result or a summary of a page; check before relying on it |
| **[O]** | another person's report: forum, issue, blog |
| **[H]** | our assumption, not tested |

## Main results

1. **The fallback decides the experience.** On the owner's voice the cloud model made no error in six commands, the local one
   got half of the command words wrong **[M, 2026-12-04]**. NEXUS changes between them without a word **[C]**.
2. **Name errors are regular.** The medium local model wrote "cloth" for "Claude" in 4 of 6 synthetic clips with the name, and never any
   other wrong word **[M]**. Errors that regular can be repaired by rule.
3. **Three verbs are not a language.** Of 24 test sentences that give an agent work, 5 were understood **[M]**.
4. **A link cannot start an agent by itself.** Claude Code and Codex fill in the text and wait for the person **[D]**. Starting
   the program with the task is the documented way that needs no pretended key press.
5. **Agents changed their defaults.** Claude Code in print mode asks for permissions since 2.1.302; Codex `exec` is read-only;
   Antigravity edits by itself **[D]**. The same spoken sentence has three different effects unless the mode is set.
6. **There is no common notification behaviour.** Buttons, replacing and staying in a list differ on each system **[D]**.
