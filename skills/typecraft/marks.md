# Dot points, arrows and the space between

Try the same words three ways. Listen for what the marks imply.

~~~text
Score · Parts · Recording

◦ Score
◦ Parts
◦ Recording

Score → Parts → Recording
~~~

The first fits on a programme spine. The second lets a musician scan for a
file. The third describes a production sequence. If each file is available
independently, the arrow tells the wrong story.

| Job | Marks to try | Example |
| --- | --- | --- |
| A little breathing room inside a line | ·  ∙ | Side A · 18 min |
| Quiet peers, stronger peers | ◦  •  – | ◦ Balcony seats |
| A single change of state | ◇  ◆ | ◆ Sold out |
| One step, then another | →  ← | Draft → Proof → Print |
| A dependent line | ↳ | ↳ Includes the interval |
| A reversible exchange | ⇄ | Piano ⇄ Organ |
| Direction of change | ↑  ↓ | Attendance ↑ 8% from May |
| A note or exception | ※  †  ‡ | ※ Doors close at eight |
| Items the reader will refer back to | ①  ②  ③ | ② Programme notes |

Use ordinary numerals for a long sequence. Give a shape or arrow a word beside
it so the meaning survives speech and font fallback. A solitary arrow pointing
at nothing is clutter. A line break can do the job of a bullet.

~~~text
Act I      The orchard
           before the rain

Act II     The orchard
           after the rain
~~~

Keep these hanging lines for fixed pitch. On a phone try this instead.

~~~text
Act I · The orchard before the rain
Act II · The orchard after the rain
~~~

In a list, set one local mark with `{"list":["Score","Parts"],"marker":"◦"}`.
Use ordinary text blocks for custom lines. Browse with `--symbols "dot points"`,
`--symbols arrow`, `--symbols notes` or `--symbols ◇`. Preview the glyphs in
the destination. Some fonts turn familiar marks into colour icons.
