# 01. Speech recognition for short commands

## 1. The task

A command is one to four seconds long, has three to twelve words and little context. It contains names that general models rarely
meet (Codex, Antigravity, NEXUS). The speaker is Indian; the computer microphone is half a metre away. One wrong small word changes
the action: "power **off** the laptop" and "power **of** the laptop" differ by one letter, and one of them does nothing.

Word error rate hides this. For commands the useful number is **action accuracy**: did the right thing happen? A repair by rule
raises action accuracy and leaves the word error rate as it was. Both should be reported.

## 2. Our own numbers

Owner bench, 2026-12-04, one speaker, 29 clips, quiet room **[M]** (`docs/testing/dictation/stt-owner-bench-2026-12-04.md` in NEXUS-Win):

| Engine | All | Commands (6) | Numbers (8) | Names right | p50 / p95 |
|---|---|---|---|---|---|
| Groq `whisper-large-v3` | 5.5 % | 0.0 % | 6.8 % | 21/23 | 314 / 526 ms |
| Parakeet TDT 0.6B v3 int8 | 11.0 % | 12.5 % | 6.8 % | 14/23 | 375 / 669 ms |
| Groq `whisper-large-v3-turbo` | 11.8 % | 37.5 % | 8.5 % | 17/23 | 271 / 354 ms |
| Moonshine, local | 28.7 % | 50.0 % | 54.2 % | 13/23 | not comparable |

Six commands are too few to give a rate; they show an order of size.

Synthetic check, 2026-12-23 **[M]**: 18 command sentences, voices `en-IN-PrabhatNeural` and `en-IN-NeerjaNeural`, Moonshine 0.1.6:

| Files loaded | Architecture given | Exact sentences | Seconds per clip* |
|---|---|---|---|
| medium | small (what the NEXUS server does) | 29/36 | 1.13 |
| small | small | 29/36 | 0.61 |
| medium | medium | 29/36 | 0.78 |

\* one run each, on a shared 4-core machine, first run without a warm-up. Not a speed comparison.

Rows 1 and 3 gave the same text for every clip that was wrong. The equal totals hide different errors: medium fails on "off" →
"of" (two clips), small fails on "type" → "tied" (one clip) and on "Antigravity this" (one clip).

Synthetic speech is clean and evenly spoken. It can show **which kind** of error appears; it cannot give a rate for real users.

## 3. What the engines offer

### Groq Whisper

- `prompt`: "Prompt to guide the model's style or specify how to spell unfamiliar words. (limited to 224 tokens)" **[D]**
  ([speech to text](https://console.groq.com/docs/speech-to-text)). The page adds that such prompts guide style and context and not
  actions.
- With `verbose_json`, each segment has `avg_logprob`, `compression_ratio` and `no_speech_prob`. The page says that values near 0
  suggest more confidence and −0.5 or lower may show problems; it gives no firm thresholds **[D]**.
- At least 10 seconds are billed for each request **[D]**. A one-second command costs as much as a ten-second one.
- Prices: 0.111 USD per hour for large, 0.04 USD for turbo **[D]**.
- Limits: the table on the [limits page](https://console.groq.com/docs/rate-limits?tab=free) shows 10 requests a minute, 100 a day,
  1,800 audio seconds an hour and 7,200 a day, for **each** of the two models **[D]**. The page text we received did not say clearly
  whether this table is for free or for paid accounts. It fits the 100 a day that NEXUS has met in use. Other sites give 2,000 or
  14,400 a day **[S/O]**; a [guide](https://www.activepieces.com/blog/groq-free-tier-daily-request-limits-2026-guide) says that the
  free limits were lowered to 100 on 2026-12-14 **[O]**. The account page is the only safe answer.

**Meaning for NEXUS.** If the limit fell from about 2,000 or more to 100 in the middle of December, a design that was fine in November runs
dry before noon in December. Together with the rejected key since 2026-12-21 this fits the time at which the owner's trouble grew **[H]**.

### Whisper hints in general

- OpenAI's guide: only the last 224 tokens count, earlier ones are dropped without a message; the model follows the **style** of the
  text, not instructions in it; the method is "not especially reliable, but can be useful in some situations"
  **[S]** ([guide](https://developers.openai.com/cookbook/examples/whisper_prompting_guide)).
- A second guide compares a word list in the prompt with a correction afterwards by a language model, and finds the correction more
  reliable **[S]** ([spelling](https://developers.openai.com/cookbook/examples/whisper_correct_misspelling)).
- NEXUS's own experience: an owner word list doubled a command in two runs on 2026-10-26 **[C]**. Seeding the wake word made the model
  invent words.

So a hint should be short, look like a normal sentence, hold only rare names, and be judged on three counts: errors, doubled text,
invented text on silence.

### Deepgram Nova-3

- Keyterms: at most 500 tokens in one request; advice is to stay with 20 to 50 terms; repeat the parameter for each term; weights such
  as `term:0.15` have no effect and give no error **[D]** ([keyterm](https://developers.deepgram.com/docs/keyterm)).
- Languages: `en-IN`, `hi` and `te` are listed for Nova-3 **[D]**
  ([models and languages](https://developers.deepgram.com/docs/models-languages-overview)).
- 200 USD starting credit that does not run out by date **[S]** ([pricing](https://deepgram.com/pricing)).
- No result for this owner's voice exists. A maker's list of languages is not a measure of quality.

### Indian English in the literature

- *Svarah* (2023): 9.6 hours, 117 speakers, 65 places in India; Whisper did clearly better than the other open models tested
  **[S]** ([arXiv 2305.15760](https://arxiv.org/abs/2305.15760v1)).
- A 2025 study of speech recognition in clinical interviews finds that some systems do well on Indian English and fail on mixed or
  regional speech **[S]** ([arXiv 2512.10967](https://arxiv.org/abs/2512.10967v1)). The owner mixes in Hindi and Telugu words.
- Sarvam publishes a model for Indian languages with its own comparison **[S, maker's claim]** ([blog](https://sarvam.ai/blogs/asr)). Not
  tested here.
- We found **no** independent 2026 table that compares Whisper large, Deepgram, AssemblyAI and Sarvam on Indian English.

## 4. The fault in the local engine's setting

`get_model_for_language(wanted_language, wanted_model_arch=None)` returns a pair: folder and size **[M]**, read from the installed library.
The NEXUS server passes only the language, ignores the returned size, and builds the recogniser with the size from its own setting
**[C]**. The library's default for English is medium. The result works because the program accepts the pair without complaint.

This is a general lesson: a function that returns "what you got" is telling you to compare it with what you asked for.

## 5. A fallback that explains itself

```
privacy on ───────────────────────────────────────────→ local
key rejected ── tell once ──→ other cloud with a key ──→ local
large: limit ── tell once ──→ turbo, if the wake check keeps its share ──→ other cloud ──→ local
network ────────────────────→ local (no notice for one failure)
```

- **Tell once** means once for each cause and day, and always in Settings.
- **A share for the wake check**: with 100 requests a day, one simple rule is that commands may use turbo only below 60 used requests
  **[H]**; the right number depends on the real ratio of wake checks to commands and can be read from the log.
- Every result carries the name of the engine that made it. Without this, reports such as "the words are wrong" cannot be examined.

## 6. Experiment to run

| | |
|---|---|
| Material | 60 commands × 2 sessions by the owner: 20 power and agent, 20 app and window, 20 with names. 10 clips of silence and room noise |
| Conditions | Groq large, turbo, Deepgram, Moonshine medium and small; each with no hint, a name list, a sentence with the names |
| Measures | word errors; right action after the parser; doubled text; invented text on silence; p50 and p95 |
| Rule | A hint goes in only if right actions rise by at least 3 of 60 and doubled and invented texts stay at zero |
| Cost | 130 clips × 3 hints = 390 requests for each Groq model, about four days at 100 a day. Use a separate key for the bench, or fewer clips |
