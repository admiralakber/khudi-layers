# A working specimen book

All four sample names work with `khudi run typecraft --sample NAME`. Try each
with `--layout flow` and `--layout grid --width 32`.

**night** uses an unbroken background to give the two bars a common scale.
**essay** gives the reader a pause between the observation and its consequence.
**windows** puts active people in the numerator and contributions in brackets.
**signal** sets the same field notes as text art, a table, a graph and a tree.

Each string in the array is a literal paragraph. Each object has one purpose.

~~~json
[
  {"heading":"Field notes"},
  {"list":["First observation","Second observation"]},
  {"note":"Instrument log"},
  {"rule":true},
  {"emphasis":"The second pulse was stronger."},
  {"table":[["Band","Calls"],["I",12],["II",6]],"caption":"Tab. 1 · Calls"},
  {"spark":[2,3,8,2],"caption":"Fig. 1 · Calls per hour"},
  {"tree":["Receiver",["Filter",["Log",["Archive"]]]]},
  {"math":"P = E ∕ Δt"},
  {"art":"░▒▓█▓▒░","alt":"A single pulse."},
  {"link":"Link in comments"}
]
~~~

For data use the exact values as well as the picture. A sparkline spans the
observed minimum and maximum. An equal series stays flat. A wide sparkline loses
the picture and keeps the values. A grid table falls back to labelled rows when
the printable ASCII cells will not fit. A tree becomes a list of paths. Art uses
its alt text in flow. Keep numeric units in the heading or caption.

Try `--symbols shading`, `--symbols maths` or a literal glyph. Hairlines are
quiet. Heavy lines close a section. Small capitals are approximations. Reserve
them for short marginal notes. Choose one family of marks within a piece.
