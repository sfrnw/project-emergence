# Transport and time

[All research topics](../README.md) | [Wave propagation](../../reports/daily/2026-12-28_exp047_summary.md)

## When does the gas remember its start?

[![Rewind on a measured surface](A05/preview.gif)](https://sfrnw.github.io/project-emergence/time/recovery.html)

[Recovery and damage](A05/REPORT.md) | [Chart data](A05/series.csv) | [Offline viewer](A05/replay.html?raw=1)

## Watch an error spread

How far does a small change travel when we run the same gas backwards?
The next three animations each follow two copies on a fixed graph with 48 vertices.
The left and right panels use different routes. Bright dots mark vertices
where the copies disagree. The numbers count different bits.

## A04 | Start with the same three differences

![A04 rewind on a 48-vertex graph. Three differences remain on intrinsic routes and five remain on balanced routes.](A04/preview.gif)

[Play A04 and change the background](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Report](A04/REPORT.md) | [Protocol](A04/SPECIFICATION.md) |
[Download the offline viewer](A04/replay.html?raw=1)

Both panels start with exactly the same two gas states. Change the
background in the player to see how preparation affects the outcome.

## A03 | Give the routes equal lengths

![A03 rewind. A single difference becomes three bits on the left and seventeen on the right.](A03/preview.gif)

[Play A03 and compare cuts](https://sfrnw.github.io/project-emergence/transport/circuits.html) |
[Report](A03/REPORT.md) | [Protocol](A03/SPECIFICATION.md) |
[Download the offline viewer](A03/replay.html?raw=1)

Both maps have two circuits of length 48. A single change can still
spread differently.

## A02 | Follow one flipped bit

![A02 rewind. One difference moves through the graph on each side.](A02/preview.gif)

[Play A02 and choose a run](https://sfrnw.github.io/project-emergence/transport/pulse.html) |
[Report](A02/REPORT.md) | [Protocol](A02/SPECIFICATION.md) |
[Download the offline viewer](A02/replay.html?raw=1)

In this run each copy pair differs by only one bit throughout the rewind.
The location changes at every step. Other runs can branch.

## How to read the animations

Each preview shows the default comparison and replicate zero. The timing
study follows 24 rewind steps and the transport studies follow 14. These are individual examples.
See each report for the full weighted comparisons. The graph layout
approximates distances for display. Only the camera rotates between ticks.
The [A01 census](A01/REPORT.md) explains the graph families.

To refresh the three transport pages from the archived standalone players,
run `node research\astra\publish.mjs` from the repository root.
To rebuild previews too, append the path to Chrome as the first argument
and optionally the path to FFmpeg as the second. Use Node 24.6 or newer.
The script checks displayed counters against the archived frames.

Build the timing page with `python -B research\astra\A05\viewer.py`.
To film its preview, run `node research\astra\A05\film.mjs` with the Chrome path.
