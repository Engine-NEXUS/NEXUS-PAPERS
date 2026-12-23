# 02. From wording to meaning

## 1. The problem in numbers

93 sentences through NEXUS's rule parser **[M]**. For giving work to an agent:

| Pattern | Understood |
|---|---|
| ask / tell X (to) ... | 5 of 5 |
| give X this task ..., give this task to X, give X a task | 0 of 9 |
| assign, have, get, let, make, send to, use | 0 of 7 |
| open / start X and do ... | 0 of 3, read as the name of an app |

5 of 24. A rule parser is exact for what its author thought of and blind to the rest. Its great merits are speed, no cost and no
surprises. The aim is therefore to keep it and to change only what happens **after** it finds nothing.

## 2. What others do

- **Voiceflow** describes a mixed design: a classic classifier gives a first result, a language model chooses, the answer is compared
  with the list of valid intents, and an invalid answer goes back to the classic result **[S]**
  ([hybrid method](https://docs.voiceflow.com/docs/llm-intent-classification-method)).
- **A 2026 study of fallbacks in mobile voice assistants** separates "outside my abilities" from "unclear", and tells the model to
  answer with exactly one label and "unclear" when in doubt **[S]** ([arXiv 2608.30738](https://arxiv.org/pdf/2608.30738)). The two need different
  replies: "I can't do that" and "say that again".
- **A 2026 guide to choosing between language models and trained classifiers** recommends a language model with a schema when the list of
  actions changes often and few examples exist, and for noisy speech a fast classifier first with the language model behind it when
  confidence is low **[S]** ([arXiv 2608.20371](https://arxiv.org/pdf/2608.20371)). NEXUS fits both descriptions.
- We found **no** source that measures how well confirmation questions prevent wrong destructive actions in voice assistants.

The papers are preprints and were read only in search extracts. They support the design, they do not prove it for NEXUS.

## 3. The fixed list, technically

Groq offers two kinds of structured answers **[D]** ([structured outputs](https://console.groq.com/docs/structured-outputs)):

| | `strict: true` | `strict: false` |
|---|---|---|
| Promise | the answer always fits the schema | tries to |
| Models listed | gpt-oss-20b, gpt-oss-120b, qwen3.8-27b, muse-spark-open | these and gpt-oss-safeguard-20b |
| Conditions | all fields required, no additional ones | |
| Not possible | streaming, tools | the same |

The page contradicts itself: a table names only the two gpt-oss models for strict. Older community reports say that a schema was
ignored **[O]** ([example](https://community.groq.com/t/structured-outputs-ignored-by-openai-gpt-oss-120b/687)). NEXUS must therefore check every answer
itself, also in strict mode.

A schema guarantees the **form**. It does not guarantee that the choice is right, or that a value was really said.

```json
{ "action": "agent_task | power_shutdown | start_typing | ... | none | unclear",
  "agent": "claude | codex | antigravity | null",
  "text": "words taken from the sentence, or null" }
```

Checks after the answer:

1. `action` is in the catalogue.
2. Each word of `text` stands in the sentence, in this order. Otherwise → `unclear`.
3. `agent` was said, also in a repaired form ("cloth"). Otherwise ask.
4. The risk comes from the **catalogue**, never from the model.

## 4. Limits

`openai/gpt-oss-20b` has the same 10 a minute and 100 a day in the table quoted in [01](01-speech-recognition-for-short-commands.md) **[D]**, for the
whole organisation. The chat uses it too. Therefore: ask only for sentences that look like a request, keep results of repeated
sentences, let the owner's "yes" teach a sentence so that it is never asked again.

## 5. Repairing names

Two rules in the code show the danger and the way:

- `sounds_like_claude`: an optional c, g, k or p, then l, an a or o, and a d, t, th or w at the end. Fits claw, clod, cloth, plod, lot.
- `watch_power`: "cloud" only before words like "has", "is", "finishes".

The first is wide, the second careful; neither helps the other. Together:

```
repair(word, place) → name          if the sound fits AND the place expects an agent
                    → word          otherwise
```

A **place** is what comes before and after: after "give" and before "this task"; after "when" and before "is done". Lists of
sentences that must stay unchanged ("give cloth to the tailor", "after the cloud backup is done") are as important as the others.
"After cloud is done" stays ambiguous; it is asked.

## 6. Doubt and risk

Two questions decide: how sure, and how bad if wrong.

| | Harmless | Changes something | Hard to undo |
|---|---|---|---|
| Rule fits | act | act | act by today's rules |
| Chooser is sure | act | say it, then act | **ask** |
| Unclear | ask | ask | ask |

The spoken question must name the action ("Shut down the laptop, sir?") and not ask "Are you sure?". The answer has to refer to
something that the owner can check.

## 7. Bringing it in

1. **Shadow**: run the chooser, write down its choice, act as before. Compare for a week.
2. **Harmless** actions only.
3. All actions, with questions where the table asks for them.

Test set: 200 sentences from people who have not seen the grammar. With 200 sentences and no wrong risky action, the true rate can still
be about 1.5 % (rule of three, 95 %). That is why risky actions keep asking, whatever the test says.
