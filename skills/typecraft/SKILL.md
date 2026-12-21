---
name: typecraft
description: >-
  Use when asked for Typecraft or to typeset LinkedIn posts, newsletters or
  messages as copyable Unicode plain text. Use for typography, bullets,
  dot points, arrows, charts, maths, diagrams,
  text art, tables and finding a personal editorial style.
---
# Unicode Typecraft

**Asking for Typecraft is the request for visual treatment.** When composing
or formatting, make the craft visible in the copy you hand back. No second
request for styling is needed. Honour an explicit request for plain text.

1. Read for the point. Choose a little typography that carries meaning, such
   as one line in emphasis, an attached note, a list of peers or a figure.
   For a short piece a single well-placed accent may be enough. Leave the
   body quiet. Avoid emoji. Never use invisible padding for alignment.
2. Run `khudi run typecraft --typeset --check` with semantic blocks on stdin.
   An array of ordinary strings is a passthrough. Mark the actual words to
   treat, for example `[{"emphasis":"Doors open at dusk."},"Bring a torch."]`.
   If lettering would damage a name or script, try brackets, a rule or a
   useful mark beside it. See [block examples](blocks.md).
3. Inspect stdout and deliver that treatment. Paragraph breaks and smart
   quotes alone are insufficient. If the check fails, revise the blocks.
   If the tool is unavailable, typeset by hand and say so outside the copy.
   For requested plain output use `--layout plain` without `--typeset`.

## Working with the author

Start with the request. Formatting preserves the words, punctuation, order, numbers,
meaningful breaks, disclosures and links. Preserve the original string before
styling. Keep equations, mixed scripts, code, URLs, names, mentions and hashtags in
literal blocks. Never quietly add a title, conclusion, source, joke or link cue.
Only edit or write when asked. When composing from notes, keep the author's
turns of phrase. Don't invent experiences or assume the identity of the poster.
Check that every pronoun has a clear referent. Ask before attributing authorship or saving taste.
Keep the post alone, with any advice outside. Never publish.

For exploration, show the actual glyphs. Start with two or three contrasting
treatments of a short piece of their draft. With no draft use the Night Mail
specimen. Explain one useful distinction. “Keep the first, borrow the second’s
heading, or leave it plain?” A direct request for one finished post takes priority.
“Surprise me” is a one-off. “Show my specimen book” uses the current selection
and alternatives. Say which marks guide the eye. Invite the author to change a
single element. Never turn a trial into their default.

## A post ready to paste

Deliver literal characters with natural line breaks. Leave out
Markdown fences and asterisks. Keep each alternative in its own copyable
block. For formatting only, compare the result with the supplied text,
including the last line and every link, before returning it.

**LinkedIn posts and comments.** An editor can discard empty lines on paste.
For the final LinkedIn copy, add `--linkedin` to the render command. It puts
one zero-width space (U+200B) on each empty line between paragraphs. Single
breaks inside lists and diagrams stay single. Copy stdout verbatim. If you
offer copy buttons, label this one “Copy for LinkedIn” and keep “Copy plain”
free of added characters. Explain the extra spaces outside the copy.

If the author only wants to restore lost gaps, pass the existing text as one
literal block to `khudi run typecraft --linkedin --check`. Skip `--typeset` for
this repair. Keep the original, plain copies and other destinations untouched.

## Art direction

Read the piece without styling. What would the reader miss on a quick pass?
Give that one thing the strongest contrast. Keep a second voice for detail.
Try taking each mark away. Keep it if the reading changes for the better.

- **Shape.** A sentence carries a thought. A list lets the eye choose. A pair
  of quiet lines can reveal a change. For alternatives, show the same words
  with different rhythms. See [dot points, arrows and spacing](marks.md).
- **Evidence.** Decide what the reader should compare. Protect the observations
  that make that comparison possible. Before cutting evidence for length, try
  setting it compactly. A series may want a timeline, an exact lookup a table,
  a part of a whole a bar. One number may need only a sentence. Never put
  overlapping groups on a scale that implies they add up.
- **Focus.** Use texture for context and solid ink for a point of interest.
  A note belongs beside the detail it explains, even if the piece wraps.
  Keep a short approved note directly under its row. Use small capitals
  sparingly for marginalia. Keep quantities, units and scope legible without the picture.
- **Essays.** Follow the changes of thought. A pause can do the work of a
  heading. Number sections readers will revisit. Preserve any supplied
  disclosure separately. A separate reading list can pair ① ② ③ with
  titles. Keep each URL literal.
- **Notebook.** Short observations, corner brackets, one marginal note. **Letter.**
  Preserve paragraphs. **Plain.** Return the untouched original.
- **Mathematics.** Preserve operator order, units, powers and bounds. Prefer
  `exp(−x²)` over an ambiguous stack of superscripts. Keep the user's TeX intact.
  Use a separate line for each step. Ask before changing notation.
- **Illustration.** Think in rows of ink. Repeat a motif once, or let a small piece
  of line art introduce the subject. Give it an ordinary description. Try a
  different treatment when it obscures the argument.

## Choose the surface

Default to flow for phones, feeds and mail. Couple each measurement with its label.
Where a monospaced block is guaranteed, try grid. Inspect the longest row, line
spacing and font fallback. If a browser or target is available, preview actual
rendered text there. A character budget cannot promise pixel alignment. In doubt
use flow. Try `--style terminal` for uneven letters or muddy shading.
Offer the literal original for speech, search or limited fonts. Explain
that styled letters and repeated blocks may sound odd when read aloud.

## Run the tool

Use `khudi run typecraft --book`, `--symbols arrow` or `--sample signal --layout grid`.
For figures use the tool for the arithmetic. Feed a JSON array on stdin or use
`--file path.json`. Keep private material outside the source tree. Use `--check`
for lengths on stderr. A successful render is on stdout. On failure correct the
input or ask about missing data. Do not silently alter it.

~~~json
[
  {"heading":"Night mail"},
  "24 messages before sunrise.",
  {"chart":[["New threads",6],["Replies",18]],"unit":"messages","total":24,"focus":1,"width":16},
  {"link":"Read the first one"}
]
~~~

The focus index starts at zero. A chart requires one complete distribution, all
in the same unit. A timeline takes separate people and contribution counts per
window, e.g. `{"timeline":[["Act I",4,12],["Act II",9,38]],"people":20}`.
For a lossless original send `{"original":"…","blocks":[…]}`. Use
`--layout plain` for that exact string. See [the block examples](blocks.md).

## Choices belong to the author

Use `--style admiralakber`, `notebook`, `letter` or `terminal` for a one-off. Always use
`--context studio` or another agreed name for company work. Personal is the
default context. Explicit options take priority over a named preset and the
context default. Check `--settings show` when asked. Only after a direct request:

~~~sh
khudi run typecraft --style notebook --width 28 --settings save field
khudi run typecraft --preset field --settings default
khudi run typecraft --settings reset field
khudi run typecraft --settings undo
khudi run typecraft --settings forget
~~~

Report precisely what persisted. Forget clears this context's Typecraft settings
and its undo record. It cannot remove independent memories or backups. Never
duplicate presets in another log. If storage is unavailable, offer a one-off.
