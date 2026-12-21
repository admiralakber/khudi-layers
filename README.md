# Unicode Typecraft

The internet was once full of people making beautiful things with very little.
A handful of characters. A fixed-width font. A screenful of imagination.

We have rather more characters now.

Try “Typeset this for a phone. Keep every word. Show me a quiet treatment and
one that feels like an old bulletin board.” Or ask for a figure, an equation,
a reading list or a little text illustration.

## Install with [Khudi](https://github.com/dsqstudio/khudi)

If you already use Khudi, run this once in your terminal. This layer works
on Khudi 0.7.3 with Git and Python 3.9 or later. No extra Python packages.

~~~sh
khudi layer add admiralakber/khudi-layers
~~~

Start a new chat in an AI app connected to Khudi. Paste your own draft and
ask in ordinary words. Try one of these.

> Use Typecraft to format this LinkedIn post. Keep every word. Show me
> two treatments, one quiet and one playful.
> Give me copyable text.

> Use Typecraft to show me five ways to use dot points and arrows in this
> reading list. Keep the links intact.

> Make a tiny chart for my newsletter with Typecraft. We lent 30 tools,
> including 15 drills, 9 saws and 6 planes. Show counts and percentages.

> Show me my Typecraft specimen book. Let me choose a style for today.

You can also run `khudi run typecraft --book` directly. Use `khudi layer
update typecraft` to get changes or `khudi layer remove typecraft` to
uninstall. Formatting and publishing are separate decisions. The tool
returns text and never connects to a social network.

## Calling the skill

In Codex, select `$typecraft` or ask “Use Typecraft on this post”.
That asks for visible typography. You can request a plain version too.
For a draft, the skill uses `khudi run typecraft --typeset --check`.
The first option rejects a render identical to plain blocks apart from
spacing. The second reports lengths. Use ordinary rendering without
`--typeset` for literal text.

## Keep paragraph breaks on LinkedIn

Try “Give me a LinkedIn copy of this post. Keep the blank lines when I paste.”
The same trick works for a first comment.

~~~sh
khudi run typecraft --sample night --typeset --linkedin --check
~~~

Some editors discard empty lines on paste. `--linkedin` puts one zero-width
space (U+200B) on each empty line in the copy. The extra characters count
towards the length. Lines within a list or diagram stay together. Omit the
flag for ordinary text. Check the spacing in the composer before posting.

## First impressions

~~~text
𝗡𝗶𝗴𝗵𝘁 𝗺𝗮𝗶𝗹

Midnight to dawn on a tiny bulletin board.

25% (6) — New threads
▓▓▓▓░░░░░░░░░░░░
𝟳𝟱% (𝟭𝟴) — 𝗥𝗲𝗽𝗹𝗶𝗲𝘀
████████████░░░░
↳ ᴛʜʀᴇᴇ ʀᴇᴘʟɪᴇꜱ ᴘᴇʀ ɴᴇᴡ ᴛʜʀᴇᴀᴅ
~~~

## Try it from the command line

~~~sh
khudi run typecraft --sample night --check
khudi run typecraft --sample signal --layout grid
khudi run typecraft --symbols "dot points"
~~~

For a phone or feed, use flow, the default. Grid is for fixed-width type.
If the font makes the bars hard to read, try `--style terminal`.

## Working on the layer

From a checkout use Python 3.9+ with the standard library. The same arguments
work after installation with `khudi run typecraft`.

~~~sh
python3 tools/typecraft.py --book
python3 tools/typecraft.py --sample signal --layout grid --width 32
python3 tools/typecraft.py --sample night --style notebook --check
python3 tools/typecraft.py --symbols arrow
python3 tools/typecraft.py --symbols "dot points"
python3 tools/typecraft.py --style terminal --sample night --layout grid
python3 -m unittest discover -s tests
~~~

Try the [dot points and arrows](skills/typecraft/marks.md) on one passage.
For uneven mathematical lettering or indistinct shading use the terminal
palette. It uses simple letters and bars. Box drawings and the original words
still rely on your fonts. Use `--layout plain` for an unstyled reading copy.

Read the [block examples](skills/typecraft/blocks.md) and [art direction
guide](skills/typecraft/SKILL.md). The [specimens](specimens) are invented.
Add a palette by copying a file in [styles](styles). Give it a unique name.
Use three characters in each ink string for a full cell, a half and the ground.
Use empty strings to omit bars. Choose glyphs of similar width.

Chart labels use raw counts and percentages rounded to a tenth, with bounds
near zero and 100%. Only the graphic rounds to half a cell, ties upwards.
A highlighted row uses the same scale. Trend values and captions stay visible.
The software checks numbers. The author decides whether the sample supports
the conclusion.

For a literal round trip keep the original in the document. Individual blocks
can add layout breaks. Styling uses Unicode mathematical letters on selected
ASCII tokens. Use literal text and maths blocks for protected material. No
global normalisation. The width check estimates terminal cells, not font
metrics. Fonts, assistive technology, search and line breaking vary. Preview
the actual destination before posting.

An explicit save keeps style, layout and width in the active Khudi profile's
private data folder. Use a separate context for each account. Context names
organise preferences inside one profile. Keep separate people in separate
Khudi homes. The tool never saves drafts or posts anything.
