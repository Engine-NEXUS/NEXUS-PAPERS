# Appendix B: the tests of the new parts, by name

Each name says what must stay true. The library holds 4,558 passing tests; these belong to the parts of this folder. In this list: 75.

## `rephrase.rs` (3)

- the words around a request are taken off
- a name is only ever one that was said
- what is to be remembered keeps its spelling

## `wordings.rs` (2)

- show *(run by hand)*
- every wording reaches its feature

## `laptop.rs` (9)

- a level is read as a step or a number
- a window is minimized by the name of its app
- a real window is minimized
- answers are worded for the ear
- steps stay inside the scale
- a change is only claimed when it was read back
- the battery answer says whether it is plugged in
- a list is spoken as words
- show the facts of this laptop *(run by hand)*

## `wake_dsp.rs` (6)

- test spec parses and labels
- the quiet chain runs only with a second check
- the quiet chain lets a quiet voice in and keeps the trainer level
- test agc matches golden tables
- test legacy is the old inline formula
- test aligned leaves loud speech alone

## `early_words.rs` (3)

- whole commands are told from the start of one
- a pause is read once and only twice in a turn
- words belong to the pause they were read in

## `window_actions.rs` (6)

- closing phrases
- placing phrases
- undo reopen redo and again
- a file or an untracked action keeps its own undo
- parts of the screen cover it without gaps
- the reply says what is still open

## `screen_numbers.rs` (4)

- numbers are understood only while they are shown
- a badge sits beside its control and never on another
- covered off screen and surplus controls get no number
- the window in front gets numbers *(run by hand)*

## `remembered_steps.rs` (5)

- writing and pointing requests are never replayed
- only a whole plan with every step confirmed is kept
- steps survive a restart sealed and are gone when forgotten
- the newest plan replaces the old one and the list is limited
- steps are forgotten by voice

## `needs_yes.rs` (5)

- button names cost what opensky says
- the older list still comes first and the new words only ask
- forty risky requests none runs without a yes
- ordinary requests are not held up
- a question names what it is about

## `unmatched.rs` (7)

- a request is not taken for an unclear answer
- a request nobody understood is never explained
- questions and talk stay talk
- a task and a shutdown are neither run nor half run
- a time nobody can read is neither an app nor a shutdown at once
- do that for me asks and never starts typing
- the question names the agent it waits for

## `repo_names.rs` (5)

- a name is found however it was written down
- a misheard long name is not taken for a shorter one
- which one is answered with a number a name or an owner
- a name is found by its sound when the letters differ
- a name that contains small words is not cut

## `screen_point.rs` (11)

- questions and drawing orders are understood
- british and american names are the same button
- other requests keep their own feature
- the right control wins
- equal controls are all shown and a row counts once
- a misheard name is found by its sound and short ones are not guessed
- text is found as a label before a part of a line
- the answer says where and admits a guess
- a heading over two lines is one label
- the own name beats another name and what is out of view is said
- the app asked about is recognised

## `thinker.rs` (9)

- the table is sound
- a key only goes to https or to this computer
- the choice needs a key a model and an address
- a change keeps what was set for the other services
- each service gets only fields it documents
- only an unknown field is worth a second try
- answers are read without the thinking
- thoughts are dropped however the stream is cut
- model lists of all shapes are read
