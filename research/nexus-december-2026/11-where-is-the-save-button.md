# 11: "Where is the save button?"

**Change 299** · 2026-12-28 · matching rules from Opensky (MIT) · 32 live questions in five programs, run twice

## Question

Can an assistant show where something is on the screen without sending a picture of the screen to anybody, quickly enough to feel immediate, and without
pretending when it does not know?

## Approach: three ways, the cheapest first

| Order | Way | Leaves the laptop | Used for |
|---|---|---|---|
| 1 | The app's own controls (Windows UI Automation) | no | buttons, fields, links |
| 2 | The text on the screen (Windows text recognition) | no | "where does it say total" |
| 3 | A picture model | only if no local one runs | everything else; the answer is called a guess |

A match has a rank. The own name beats another name of the same button; a whole label beats a part of one. Names that sound alike count, except short ones,
because those are guesses.

**Honest answers are part of the design:** greyed out, scrolled away, in a window that is not in front, three of the same name. Each has its own reply.

The marks (up to 8) let clicks through, go after 7 s (20 s for drawings), and vanish when the window moves. Nothing is ever clicked.

## Method

32 questions in a test form, Calculator, Character Map, a web page in Edge, and Paint. For every one the script compared **where the mark was drawn** with
where Windows says the control is. The spoken answer alone did not count.

## Results

| | First run | After repairs |
|---|---:|---:|
| Right | 24 of 32 (75 %) | **30 of 32 (94 %)** |
| Time to find it, middle | 391 ms | **93 ms** |
| Slowest | 2.3 s | 1.5 s |

By program, second run:

| Program | Questions | Right | Usual time |
|---|---:|---:|---|
| Test form | 10 | 10 | 93 to 140 ms, text 490 ms |
| Calculator | 4 | 4 | 56 to 78 ms, one 396 ms |
| Character Map | 2 | 2 | 69 and 86 ms |
| Web page in Edge | 11 | 10 | 71 to 147 ms, text 1.4 to 1.5 s |
| Paint | 5 | 4 | 64 to 140 ms |

The script called one more answer in each run wrong. Both were checked by hand and were right: it expected the label and the mark was on the field, or two
drawings that are meant to stay together.

**The two misses** were spelling. Paint says "Colours", the page "Add to favourites"; the questions said "colors" and "favorites". British and American
spelling now count as the same. A test covers the repair.

**Why the time fell by three quarters:** before every search NEXUS asked which window it was, and a browser took about 1.8 s to tell its page address. Now that
is asked only when the text or a picture is really needed. Buttons on the web page went from about 1.9 s to about 0.07 s. "I don't see it" came after up to
9 s, because NEXUS waited for a local picture model that was not running; it now takes 0.7 to 1.7 s.

## Limits

- The third way, the picture model, was not tried: the test copy has no key.
- Only the main monitor.
- The questions were given as text. Mishearing comes on top.
- The spelling repair was not part of the counted run.

## Where it is

`src-tauri/src/screen_point.rs` (1,151 lines, 11 tests), `frontend/src/stage/ScreenMarks.tsx`.
