# 07: Not asking the model twice

**Change 294** · 2026-12-27 · code taken from bungeejump (Apache-2.0) · run live on a hidden desktop

## Question

In Ghost mode a request that no built-in command understands is planned by a language model. The same request in the same app was planned again every
time. When may an old plan be used without asking the model?

## Rule

A plan is remembered only when

- it ran to its end, **and**
- every single step was seen to work, **and**
- the request does not write something ("draft an email"), point at something ("make it bigger") or happen in a drawing app.

Every replayed step passes the same refusals as a new one. If a step no longer fits, the assistant stops, says so, and forgets the steps. If nothing had run
yet, it plans again. Similar requests go to the model as a hint, with typed text masked.

The file is encrypted, holds at most 200 requests, and is rewritten as a whole, so forgotten steps are really gone. Three spoken commands belong to it:
"what steps do you remember", "forget those steps", "forget all the steps you learned".

## Results

| Test | Result |
|---|---|
| Request planned, carried out, asked again with no plan at hand | the same step ran without a model |
| The three spoken commands | did what they say |
| Three requests in a row | worked off one after the other |
| Tests of the module | 5, including restart, limit and forgetting |

**A fault found on the way:** three requests in a row crashed the program, because each queued request ran inside the one before it. Now only the first
one works off the queue.

## Limits, and why it earns no star yet

- Real clicks and shortcuts in a replay were not run: the hidden desktop refuses them.
- The planning setting is off by default, so most users will not meet this feature.
- How often a remembered plan still fits after an app update is unknown.

## Where it is

`src-tauri/src/remembered_steps.rs` (410 lines).
