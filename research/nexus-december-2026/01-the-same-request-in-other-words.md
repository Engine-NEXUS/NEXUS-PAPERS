# 01: The same request in other words

**Change 285** · 2026-12-26 · measured on text, on synthetic speech, and in 33 live turns

## Question

A voice assistant has a grammar for each feature. People do not know the grammar. How often does an ordinary wording reach the right feature, and
how far can that be raised without a language model, so that it stays fast, free and private?

## What was wrong

- Each feature knew a few sentences. Anything else went to the chat model, which can talk but cannot act.
- Of 915 everyday sentences, 518 (56.6 %) reached the right feature. "Can you pause the music", "check my email" and "which agents are running" did not.
- NEXUS could not change volume or brightness and did not know the time, date, battery, free space or memory. The chat model answered that it had no access.
- A loose grammar took any words as a name: "show me my chat with mom" was read as opening an app called "me my chat with mom".
- A sentence nobody understood could still be answered with "On it, sir".

## Method

**The rule layer.** One new module, `rephrase.rs`, works in two steps:

1. It takes off the words around a request ("can you … for me please", "I want you to …").
2. One rule for the **whole** sentence turns it into a sentence the existing grammars know.

Three properties were fixed beforehand:

- It never acts on its own. The known sentence takes the normal way, with the normal confirmations.
- A name in the result is always one the speaker said.
- A sentence that only mentions a command matches no rule.

**The order.** The layer runs when no strict grammar matched, and before the loose ones.

**The sentences.** Four files, checked by the real parser on every run of the test suite:

| File | Purpose | Sentences | Written when |
|---|---|---:|---|
| `wordings.txt` | the list the rules were written for | 954 | before looking at the grammar |
| `unseen.txt` | first blind set | 187 | before the parser had seen them |
| `unseen-2.txt` | second blind set | 131 | after the first blind set had been repaired |
| `mentions.txt` | talk that only contains a command word | 70 | as counter-examples |

A blind set counts only once. After its misses are repaired it becomes an ordinary regression set, which is why a second one was written.

## Results

| Set | Right on the first try | Share | After repair |
|---|---:|---:|---:|
| Main list, before the change | 518 of 915 | 56.6 % | all 954 |
| First blind set | 166 of 188 | 88.3 % | all 187 |
| **Second blind set** | **121 of 131** | **92.4 %** | all 131 |
| Talk that must do nothing | 69 of 70 | 98.6 % | all 70 |

One sentence of the first blind set ("What did mom say") was moved out afterwards, because it is talk on purpose; hence 188 and 187.

**The number to quote is 92 %**, the first try on the last blind set. "All" only says that the known sentences keep working.

Other data used:

| Data | Amount | Result |
|---|---:|---|
| Sentences really heard in a living room, not meant as commands | 119 | one started something, apart from greetings |
| Commands spoken by two computer voices through the local speech engine | 40 × 2 = 80 | 80 reached the feature of the written sentence |
| Live turns in the full app, two rounds | 33 | second round right on all |

## What only the live run showed

1. "Brightness up" worked and then said it had not. Windows reports the old level for a moment; NEXUS now waits up to 1.2 s for the new one.
2. "Keep in mind that …" was saved under one name and looked for under another, so the question went to the cloud model.
3. "Minimize character map" failed, because only a short list of apps was known.

None of these was visible in unit tests.

## Limits

- The sentences were written by the same author as the rules, even the blind ones. Other people will find other wordings.
- English only.
- No person spoke to this version during the test. A larger set, with several authors, is being built separately.

## Where it is

`src-tauri/src/rephrase.rs` (407 lines, 3 tests), `src-tauri/src/laptop.rs` (590 lines, 9 tests), `src-tauri/tests/fixtures/wordings/`.
Run: `cargo test --lib wordings:: -- --test-threads=1`.
