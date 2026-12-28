# 09: Project names for everyone

**Changes 296 and 298** · 2026-12-28 · 77,780 public names, 48,784 sentences, 144 sound clips

## Question

"Approve pull request 5 in nexus win" must find `NEXUS-Windows`. The lookup worked for the author's own projects. Does it work for a user in Bengaluru,
Osaka or Lagos, whose projects have quite different names?

## What was wrong

- A project name could be one word only, in every GitHub command.
- Five names of the author's projects were built into the code, and "service" always became "servx", for every user.
- Small slips picked the wrong project: "sample 4" found `sample5`, "calculator app" found `calculator`.
- "Which one?" named only owners, and no answer to it was understood.
- Projects after number 300 were missing without a word about it.

## Data

**Names.** 77,780 public project names from eight regions, 28,078 of them from India. Only names were read, nothing else. GitHub allows only the letters
a to z, digits, "-", "_" and "."; of all names none had another letter. Japanese, Chinese, Russian and Hindi names arrive in Latin letters.

**Owners.** Names were dealt out to made-up owners with 300 projects each, because a lookup gets harder as the list grows.

**Sentences.** Ten commands. 33,592 sentences before the change, 15,192 after it with harder cases added.

**Sound.** 144 sentences in nine English accents (India, Singapore, Hong Kong, Nigeria, Kenya, Philippines, Britain, Ireland, USA), computer voices,
through the speech engine used on the laptop.

## Approach

One lookup, only against the user's own list, in this order: spelling without capitals, dashes, dots and accents; "dash" and "dot" said aloud; numbers as
words; small words inside names; the beginning of a name; a few wrong letters; last, the sound.

Two rules keep it safe: **a number must always be the same**, and **when two fit equally, the assistant asks.** The question can be answered with a number, a
name or an owner. Commands that change something still ask for a yes afterwards.

## Results from text

| How it is said | Before | Now |
|---|---:|---:|
| The words of the name | 92.0 % | **99.9 %** |
| "the … repo" | 82.8 % | **99.9 %** |
| One glued word | 99.9 % | 100 % |
| One wrong letter | 82.9 % | **99.4 %** |
| "dash" said aloud | not measured | 99.8 % |
| A number as a word | not measured | 99.4 % |
| Only the first two words | not comparable | 93.9 %, and 5.7 % rightly asked |
| A project that is not in the list | not measured | 93.5 % nothing or "not found", **2.7 % a wrong project** |

| Region, now | Right |
|---|---:|
| India | 98.6 % |
| Japan | 98.6 % |
| China | 98.6 % |
| Russia | 98.4 % |
| Arab countries, Iran, Turkey | 98.2 % |
| Europe | 98.2 % |
| Africa, Latin America | 97.7 % |
| Korea | 97.1 % |

The spread between regions is 1.5 points. No region is left behind.

## Results from sound

| Clips | Before the sound rules | Now |
|---|---:|---:|
| First 82, used to find the rules | 52 (63 %) | 71 (87 %) |
| **62 kept aside, first try** | not measured | **49 (79 %)** |
| The same 62 after two more general rules | | 54 (87 %) |
| India, all 60 | | 54 (90 %) |

**79 % is the honest figure for a name nobody has tried.** Text gives 99 %, sound 79 %: the lookup is no longer the weak part, the hearing is. Mostly the
command word was misheard and not the name. What remains are names turned into other words ("ring" for rain).

**A negative result:** teaching the speech engine the user's project names made it worse, 49 instead of 52 of 82. It was left out.

## Live

- With the author's 134 real projects, reading only: "the second one", an unclear "hmm", four commands heard wrong, an unknown name.
- A small GitHub of its own for the test, with 1,250 projects and an organisation with 777: all read, page by page. An error on page 2 kept the old list.
- Two questions (approve, close, for a pull request that does not exist) were cancelled by a recorded "no".

## Limits

- No person's voice, and no real account with more than 134 projects.
- No "yes" was given to a command that changes GitHub.
- The 2.7 % wrong projects are nearly all comments with an unknown name. The project and the text are read aloud first.

## Where it is

`src-tauri/src/repo_names.rs` (439 lines, 5 tests). Independent tests of an earlier version: [paper 10](10-two-independent-cloud-tests.md).
