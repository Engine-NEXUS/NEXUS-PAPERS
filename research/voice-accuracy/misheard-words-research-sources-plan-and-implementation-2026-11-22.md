# Fixing misheard command words: research sources, research plan and research implementation (2026-11-22)

Companion to the engineering record [`features/59-misheard-command-correction-plan-and-implementation.md`](../../features/59-misheard-command-correction-plan-and-implementation.md).
That file says what was built. This file says **what we read, what we set out to test, how each test was run, what the
numbers were, how much they can be trusted, and how each result changed the design**.

Original notes this builds on (WINDOWS repository, PR 67): `docs/research/voice-accuracy/06-how-assistants-fix-misheard-words-and-the-nexus-plan-2026-11-17.md`
(the survey and prototype) and `09-free-for-everyone-advisor-plan-2026-11-17.md` (the free-for-everyone constraint).

---

## 1. Research questions

- **Q1.** How do assistants and dictation tools recover a word the recogniser got wrong, and which of their methods fit a
  free, on-device, command-first assistant on an ordinary Windows laptop?
- **Q2.** Can sound similarity, computed on the laptop with no model and no network, recover NEXUS's real slips without
  changing correct commands or ordinary talk?
- **Q3.** Does telling Groq's Whisper about the user's own world (a prompt) help, and does it harm anything?
- **Q4.** Can the recogniser's own confidence tell a right command from a wrong one, so NEXUS knows when to ask?
- **Q5.** When two names are about equally close, can NEXUS ask "which one?" without asking nonsense on a real user's
  app list, and does the answer flow work in the real app?

---

## 2. Sources

Vendors publish papers and help pages, not their production systems. Each row says what the source actually supports.
Vendor accuracy figures are the vendors' own and unverified.

### 2.1 Products: official documentation

| Product | What the source supports | Source |
|---|---|---|
| Windows Voice Access | Errors come from sound-alike words ("sink" / "sync"); "correct that" shows **numbered alternatives**; "spell that"; "add to vocabulary" | [Microsoft support: correct text with voice](https://support.microsoft.com/en-US/accessibility/windows/voice-access/correct-text-with-voice) |
| Dragon (Nuance) | A misrecognised **command** is corrected by repeating it so it is recognised next time; dictation uses a numbered correction box; only deliberate corrections teach the model | [Dragon help: correcting misrecognized commands](https://www.nuance.com/products/help/dragon/dmpe43/enx/dmpe/Content/Correction/correcting_misrecognized_commands.htm) |
| Talon Voice | Programmable grammars; homophone groups with one canonical word; a `phones` command listing alternatives | [Talon docs](https://talonvoice.com/docs/), [community homophones](https://wolfmanstout.github.io/wolfmanstout_talon/core/homophones) |
| Home Assistant Speech-to-Phrase | Recognises **which known phrase** was said from templates plus the home's own names; names kept exactly as written; trades flexibility for speed and local operation | [speech-to-phrase](https://github.com/OHF-Voice/speech-to-phrase), [hassil](https://github.com/home-assistant/hassil) |
| Wispr Flow | Language-model clean-up using the active app and nearby text; personal dictionary updated when the user corrects a spelling; context skipped if slow | [Wispr docs: context awareness](https://docs.wisprflow.ai/articles/4678293671-feature-context-awareness) |
| Superwhisper, Aqua Voice | Per-mode prompts, custom vocabulary and replacements; marketing-level evidence only | [Superwhisper comparison](https://ai.superwhisper.com/vs/aqua-voice), [Aqua vs Superwhisper](https://www.getvoibe.com/resources/aqua-voice-vs-superwhisper/) |
| Siri (secondary) | On-device adaptation to frequent contacts and new words | [MacRumors iOS 15 guide](https://www.macrumors.com/guide/ios-15-siri) |
| Groq speech-to-text | The `prompt` parameter (up to 224 tokens) biases Whisper's spelling and style; `verbose_json` returns segment-level `avg_logprob` | [Groq docs: speech-to-text](https://console.groq.com/docs/speech-to-text), [Groq rate limits](https://console.groq.com/docs/rate-limits) |

### 2.2 Research papers and research blogs

| Finding | Source |
|---|---|
| Letting decoding enter a **context graph of the user's entities** cut errors on named-entity utterances by 57% | [Apple ML Research: class LM and word mapping](https://machinelearning.apple.com/research/class-lm-and-word-mapping) |
| Server-side rescoring; two-pass "Hey Siri" with speaker recognition; streaming transformer | [server-side rescoring](https://machinelearning.apple.com/research/server-side-rescoring), [Hey Siri](https://machinelearning.apple.com/research/hey-siri), [streaming transformer](https://machinelearning.apple.com/research/streaming-transformer) |
| **Contextual biasing**: user phrases (contacts, places) injected into decoding with their pronunciations | [McGraw et al. 2016](https://arxiv.org/pdf/1603.03185v2.pdf), [Google Cloud SpeechContext](https://docs.cloud.google.com/python/docs/reference/speech/2.10.0/google.cloud.speech_v1.types.SpeechContext) |
| A **phonetic** lexicon lets the model spell rare words it never trained on (16% relative error reduction over the earlier biasing method) | [Phoebe, phonetic biasing](https://arxiv.org/pdf/2310.00141v1) |
| On-device personalisation with associative memory | [arXiv 2110.02220](https://www.arxiv.org/pdf/2110.02220) |
| Language-model correction **over-corrects** unless given phonetic readings; most errors are sound confusions | [Yamashita et al. 2025](https://arxiv.org/abs/2505.17410), [CASLU 2022](https://arxiv.org/abs/2203.12067) |

### 2.3 Data and tools used

| Item | Use | Licence |
|---|---|---|
| CMU Pronouncing Dictionary | word → phonemes for the matcher | BSD-style (notice in WINDOWS `THIRD_PARTY_NOTICES.md`); the GPL Python wrapper is **not** used |
| Windows SAPI voices (David, Zira) | synthetic test clips for the prompt A/B | system voices, local only |
| Groq `whisper-large-v3-turbo` | the recogniser under test | the owner's existing key, read from Windows Credential Manager in-process |
| The owner's app registry (`%APPDATA%\nexus\app_cache.json`) | real-list probe | local, read-only; never copied into a repository |

### 2.4 What the search did not find

Product-level documentation of how Siri's app-name vocabulary, Gboard or Talon decoding work; independent accuracy
benchmarks for any dictation tool; any published "ask which one" accuracy study.

---

## 3. What the sources add up to

Every command assistant does five things, and the design copies them in this order:

1. **Know the user's world** (apps, contacts, places) and use it before and during recognition. → speech prompt (Q3) and
   the closed list for the matcher (Q2).
2. **Keep alternatives and choose by sound.** → phoneme matcher (Q2).
3. **Use the sentence shape** (the word after "open" is an app). → the matcher runs per slot, today only the app slot.
4. **Learn from deliberate fixes only** (Dragon's lesson). → the answer to a question is the training signal (Q5).
5. **Ask with numbered choices when unsure, never guess silently** (Voice Access, Dragon, Talon). → "which one?" (Q5).

Two warnings from the sources shaped what was **not** built: a language model over every command over-corrects and adds
latency (Yamashita et al.), and irrelevant hints hurt (Google Cloud's own documentation), which is why the prompt had to
be measured before being switched on.

---

## 4. Research plan

| # | Hypothesis | Method | Pass condition | Feeds plan step |
|---|---|---|---|---|
| H1 | Phoneme distance against a closed per-slot list recovers real slips | Python prototype on real and noted slips plus ordinary sentences | most slips fixed, **zero** ordinary sentences changed | 3 |
| H2 | The same in Rust, inside the memory budget, rarely suggests for unrelated words | unit tests on a 101-app fixture, real slips, 3,869 dictionary words; threshold grid | 0 wrong suggestions on slips; low suggestion rate on unrelated words; < 1 MB heap | 3 |
| H3 | A prompt built from the user's apps improves names and does not invent text | A/B over synthetic clips: commands, talk, noise; four prompts | more right names; no new text on silence or noise | 1 |
| H4 | `avg_logprob` separates right from wrong short commands | distributions over the A/B transcriptions | clear gap between right and wrong | 2 |
| H5 | A two-name question can be asked safely on a real list, and the answer flow works end to end | probe on the owner's 320-app list; live run of a release build | only plausible pairs; ask → answer → open → learn observed in the app | 4 |

Rules for every experiment: no audio or personal data leaves the laptop except the A/B clips sent to Groq; the owner's
files are read, never copied into a repository; thresholds chosen on a set are reported as optimistic for that set.

---

## 5. Research implementation and results

### 5.1 H1: the Python prototype (`scripts/sound_fix_prototype.py`, 2026-11-17)

**How.** Standard library plus CMUdict. Heard words → phonemes; compared with a closed list for the slot the sentence
shape expects; phoneme edit distance with cheap sound-alike swaps; accept only when the best clearly beats the second.

**Result.** 18 real or noted slips: **16 corrected** ("open load pad" → notepad, "open brief" → brave, "open spot if I" →
spotify, "open vs coat" → vs code, "send down my laptop" → shut down, "ghost moon" → ghost mode). **0 of 15** ordinary
sentences or correct commands changed. Misses: "hook up anti pilot" went to copilot with a **0.07** margin (the case that
motivated the "which one?" question) and "send on my laptop" (no verb rule).

**Trust.** A smoke test: 18 cases, thresholds set while looking at them, hand pronunciations for brands, no audio.

### 5.2 H2: the Rust matcher (`sound_match.rs`, WINDOWS PR 69)

**How.** Same algorithm in Rust. CMUdict compacted into a 2 MB table embedded in the executable plus a hand table for
brands. Costs: vowel↔vowel 0.35, confusable consonant group 0.4, other substitution 1.0, insert/delete 0.8; distance
normalised by the longer sequence. Threshold grid printed by `cargo test --lib tune_grid -- --ignored --nocapture`.

**Result (101-app fixture).** 23 typical and real slips: **20 right, 0 wrong, 3 no suggestion** ("slap", "zoom in",
"word pad"). The 8 real slips from the owner's logs: **8/8**. Unrelated dictionary words: **3.9%** got a suggestion
(149 of 3,869), each costing one question, never an action. Chosen thresholds: `MAX_DIST` 0.34, `MIN_MARGIN` 0.16.
Heap about 0.5 MB; about 1 ms per query over 100 apps (debug build).

**Trust.** The fixture is a typical list, not a real one; the slip set chose the thresholds, so true rates are somewhat
worse.

### 5.3 H3: the speech-prompt A/B (`scripts/prompt_ab.py`, WINDOWS PR 70)

**How.** 42 clips synthesised with two Windows SAPI voices: 30 commands, 6 ordinary sentences, 6 silence/noise. Each clip
was sent to Groq `whisper-large-v3-turbo` with `language=en`, `temperature=0` under each prompt (168 calls). Scored per
arm: command clips with the right words, ordinary talk kept, repeated words, app names that were never said, and
whether noise produced any text or command words.

**Result.**

| Prompt | Commands right | Talk kept | Invented app names | Noise → any text | Noise → command words |
|---|---|---|---|---|---|
| A neutral (default) | 25/30 | 6/6 | 2 | 1/6 | 0/6 |
| B fixed command sentences (old opt-in) | 25/30 | 6/6 | 2 | **6/6** | **6/6** |
| C bare list of the user's apps | **28/30** | 6/6 | 2 | 1/6 | 0/6 |
| E list with a framing sentence | 28/30 | 6/6 | 2 | 4/6 | 1/6 |

The three clips the lists fixed were all "antigravity" ("Open anti-gravity." → "Open antigravity."). The old prompt
turned **every** noise clip into command words, the opposite of what it was for. A framing sentence brought noise
leakage back, so the shipped hint is the bare list.

**Trust.** Clean synthetic speech from two voices; the gain (+3/30) is an upper bound and rests on one word. Real
microphone audio was not tested; the setting therefore stays off by default.

### 5.4 H4: confidence (WINDOWS PR 71)

**How.** The same 168 transcriptions, requested as `verbose_json`; `avg_logprob` grouped by outcome.

| Clips | Count | min / median / max `avg_logprob` |
|---|---|---|
| command, right words | 106 | −0.77 / −0.48 / −0.16 |
| command, wrong words | 14 | −0.59 / −0.45 / −0.24 |
| ordinary talk, right | 24 | −0.42 / −0.28 / −0.11 |
| silence/noise, text invented | 23 | −1.27 / −0.59 / −0.19 |

**Result.** H4 rejected: right and wrong commands overlap almost completely (medians −0.48 and −0.45). Short commands
score low whether right or not. Groq gives one value per segment, not per word, so "ask about the low-confidence word"
cannot be built on it.

**Consequence.** The ask decision moved to the **sound-match margin**, which did separate right from wrong in 5.2.

### 5.5 H5a: two-name questions on the owner's real list

**How.** A throwaway, never-committed test loaded the owner's registry (320 apps, 836 search keys) and ran 69 typed
phrases (likely slips and plain names) through the single matcher, the tiered text lookup and the new pair search,
printing distances.

**First result (tuned on 5-app lists, runner-up slack 0.06).** 23 phrases produced a pair; most were nonsense:

| Phrase | Pair (distance) | Why it is wrong |
|---|---|---|
| lock | clock 0.20 · link 0.29 (Phone Link) | "link" is one word of a longer name |
| trey | trae 0.29 · drive 0.39 (Google Drive) | runner-up far, and part of a longer name |
| photo | photos 0.16 · auto 0.29 (a game title containing "Auto") | part of a longer name |
| said | zed 0.13 · cert 0.25 (Windows App Cert Kit) | part of a longer name |
| chart | chat 0.29 · smart 0.36 (Smart Switch) | part of a longer name, far |
| canvas | canva 0.19 · compass 0.29 (MongoDB Compass) | part of a longer name |
| storm | store 0.16 · steam 0.23 (Steam Support Center) | part of a longer name |
| jim | vim 0.33 · gmail 0.39 | runner-up beyond the single-suggestion limit |
| x | x64 0.00 · x86 0.00 (VS command prompts) | version tags, not names |

**Analysis.** Every bad second choice had matched one word of a multi-word name, or sat at 0.39, inside the slack and
beyond the 0.34 limit a single suggestion must meet. Short alias keys ("link", "drive", "auto", "cert") are cheap to
reach from any short phrase.

**Two rules, then re-run.** (1) Both choices must match on the app's **whole name** (parenthesised tags, versions and a
Google/Microsoft/Windows prefix may be dropped; a prefix must cover at least 60% of the name). (2) No slack: the runner-up
must meet the same 0.34 limit. Result: only **Slack/Skype** ("slap", 0.25/0.34), **Windsurf/Winword** ("windsor",
0.29/0.30) and **Kiro/Curl** ("kilo", 0.28/0.29) remain; every other phrase keeps the earlier behaviour (one "did you
mean", an exact open, or nothing).

**Trust.** 69 typed phrases chosen by us, one user's list. It shows the rules remove the nonsense found; it does not
measure how often real speech produces a pair.

### 5.6 H5b: the live run

**How.** A contributor release built from the PR branch, started on its own hidden Windows desktop in quiet mode with a
debug port, driven through its real commands (`execute_command` for "open X", `orchestrator_process` for answers). The
shared registry files were backed up first and restored after.

**Result.** "slap" → "I heard 'slap' — Slack or Skype? Say one or two."; "no" dropped it; a bare "yes" asked again;
"the first one" opened Slack and stored `slap → Slack`; the next "slap" opened Slack with no question; an ordinary
sentence while a question waited was handled normally. One new gap: "windsor" was asked as "did you mean Where Winds
Meet?" because the older **substring** tier (key "winds") answered before the sound search. Rule (3) followed: a
whole-name sound pair beats a Contains/Fuzzy text guess. After a rebuild "windsor" asked "Windsurf or Winword?".

**Trust.** Typed input through the real command path, not microphone audio. A second batch was invalidated because
something relaunched the owner's personal build mid-run; the new mumble re-ask wording was therefore only unit-tested.

---

## 6. Threats to validity

- **Synthetic audio** (5.3, 5.4): two clean SAPI voices, no room noise, no accents; real microphones in this project are
  known to deliver gated, near-silent input at times.
- **Thresholds chosen on the test sets** (5.1, 5.2, 5.5): reported rates are optimistic for those sets.
- **One user's app list** (5.5): another user's list will produce different near-ties.
- **Typed, not spoken, phrases** (5.5, 5.6): sound confusions were imagined from known slips, not recorded.
- **Small counts**: 18, 23, 30 and 69 items; differences of one or two items are not meaningful.

---

## 7. How each result changed the design

| Result | Design change |
|---|---|
| 5.1 tiny margin on "anti pilot" | a close call becomes a question, not a guess (step 4) |
| 5.2 3.9% suggestion rate on unrelated words | a sound hit is always a question and can never launch on its own |
| 5.3 old prompt turned noise into commands; framing sentence leaked | shipped a bare list of the user's most-used apps, kept off by default |
| 5.3 hint empty because use counts were all 0 | `count_use` counts the app actually opened |
| 5.4 confidence overlaps | step 2 dropped; the margin decides when to ask |
| 5.5 nonsense pairs from parts of longer names and far runner-ups | whole-name rule; `PAIR_SLACK` 0 |
| 5.6 substring guess answered first | a whole-name sound pair beats a Contains/Fuzzy guess |

---

## 8. Next research

1. **Real-microphone trial** (10 minutes, owner's voice, `sttCommandHints` and `sttLogConfidence` on): re-check 5.3 and
   5.4 on real audio, and count live `[SOUND-MATCH] ... both` lines.
2. **Confusion set from real logs** (plan 06): 200+ slips from `missed_intents.jsonl`, learned corrections and trials,
   and 200+ must-not-change sentences; report corrected / wrongly corrected / asked / left alone with numerators and
   denominators. Ship further steps only if wrong corrections stay near zero.
3. **Step 5 design question**: store a correction under its phoneme key and require two sightings. What phoneme distance
   should count as "the same slip again"? Measure on the confusion set before choosing.
4. **Other slots**: verbs ("send down" → "shut down"), modes ("ghost moon"), contacts; each needs its own closed list
   and its own must-not-change set.
5. **Many users** (plan 09): repeat 5.5 on several real app lists before trusting the whole-name rule broadly.

## 9. Reproducing

- Prototype: `python scripts/sound_fix_prototype.py` (WINDOWS repository).
- Matcher grid: `cargo test --lib tune_grid -- --ignored --nocapture` in `src-tauri`.
- A/B: `python scripts/prompt_ab.py --out <dir> gen`, then `run` (needs a Groq key in `GROQ_API_KEY`), then `report`.
- Unit tests for steps 3 and 4: `cargo test --lib -- sound_match offer:: app_registry:: replies_to who_may_answer`.
