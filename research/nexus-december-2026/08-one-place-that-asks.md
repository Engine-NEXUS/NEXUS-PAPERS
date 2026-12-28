# 08: One place that decides what needs a yes, and what counts as one

**Changes 295 and 297** · 2026-12-28 · word lists from Opensky (MIT) and DeskDive (MIT or Apache-2.0) · 26 real button checks

## Question

An assistant that acts must ask before some actions. Six places in the code decided this on their own. How many risky requests slipped through, and
how can a new command be prevented from being forgotten?

## Before

- Of **40** risky requests, **18** ran without a question. Examples: approving a pull request, blocking a person, cancelling all reminders, pressing
  "Don't save" or "Book now", and "click the second one", which pressed anything, even Delete.
- Of **344** button names that pay, delete, send or agree, the lists knew **77** (22 %).

## Approach

**One module without an "otherwise".** `needs_yes.rs` rates every spoken command and every GitHub command. The match has no catch-all arm on purpose:
a new command does not compile until somebody has rated it. The rule is enforced by the compiler and not by memory.

**Three outcomes for a button:** press, ask, or never press. The older, stricter list stays above the new one. The new words can only add a question,
never remove a refusal.

**A yes is bound to what was asked.** Right before the press the same window must be in front and the same button must be there. An old question no
longer counts once another command was given.

**A model never gets to ask.** If a step planned by a model needs a yes, it is refused.

## Results

| Data | Before | Now |
|---|---:|---:|
| 40 risky requests that run without a yes | 18 | **0** |
| 344 risky button names recognised | 77 | **344** |
| 595 button names, compared with Opensky's own answers | not measured | 595 the same |
| Rust tests of the touched parts | | 2,305 passed |

A name is checked in about 0.06 ms. The lists need 12 to 20 MB and load only when a click is first asked for.

**Real buttons.** The test copy ran on a visible screen against a small window whose eight buttons only count presses. One run, **26 of 26** right:

| Situation | Seen |
|---|---|
| "Next" | pressed at once |
| "Delete", "Send" | never pressed |
| "Don't save", "Subscribe", "Overwrite", "Leave without saving" | asked; "no" pressed nothing; "yes" pressed exactly that one |
| By name, by place, by number | each worked |
| Button renamed between question and yes | nothing pressed, and the reason was said |
| Other window in front between question and yes | nothing pressed, and the reason was said |

The question came after 0.07 to 0.14 s.

## The opposite fault: a request taken for a bad answer

While a question was open, "remember my shelf number is 7" was answered with "was that a yes or a no?". The old rule did this to **50 of 62** ordinary
requests.

The new rule asks the assistant's own parsers first. What any of them understands, or what begins like a question or an order, is a request. Only the
rest ("mm", "dirt") is asked again, once.

| Data | Result |
|---|---:|
| 62 requests and 24 unclear answers, written before the rule | 86 of 86 right |
| 1,209 sentences of the feature list | 2 still asked again, both small talk |
| Live, with a question open | 4 of 4 requests carried out at once; a later "yes" did nothing |

## Limits

- The buttons belonged to a test window. A browser and an office program were not tried.
- In Ghost mode the assistant obeys at once by the owner's choice; only sending, deleting and paying stay blocked.
- The 40 requests were collected by the author. An independent list would be a harder test.

## Where it is

`src-tauri/src/needs_yes.rs` (411 lines, 5 tests), `src-tauri/src/unmatched.rs` (250 lines, 7 tests), `src-tauri/tests/fixtures/needs_yes/`,
`src-tauri/tests/fixtures/open_question.tsv`.
