# Project Emergence notebook

[Open the index](../../docs/notebook/index.html) · [First entry](../../docs/notebook/001.html) · [Original reports](../README.md)

**Aleksandr Safronov** · *in collaboration with AI*

The front page originally displayed a count of research sessions on a single changing page. These entries are retrospective accounts written from the surviving records. An entry can cover several experiments. Its date refers to the research session. The source links preserve the original wording, including initial claims that later reviews narrowed.

## Order

- Entries 1–6 draw on the [research log](../../RESEARCH_LOG.md) and individual reviews. Entries 7–41 follow the numbered daily reports.
- Entry 42 includes the three successive rewind tests EXP-020, EXP-020b and EXP-020c. The counter reached 42 at 4dbbe9e. Entries 43–55 follow the progression through EXP-046.
- The parallel records for EXP-019 and EXP-047 identify sessions 56 and 57. EXP-048 follows as entry 58. All three are dated 28 December. The project integrated these branches at c0f8487.
- Later batches use the order of the experiment groups recorded by the project. Numbers 64–66 cover EXP-060, EXP-062 and EXP-064. Numbers 67–68 cover EXP-062b and EXP-068. Entries 69–70 follow EXP-066 and EXP-066b. Entry 71 covers replica exchange and 72 covers the integrated curvature runs. Entries 73 and 74 cover the first two-control study and the follow-up with a narrower comparison.

## Maintaining the archive

Add the next numbered record to a JSON file here. Supply a title, a one-sentence finding, two readable paragraphs and the remaining uncertainty. Extend the source mapping in [the generator](../../src/emergence/build_notebook.py). Give the entry a figure in [the figure module](../../src/emergence/notebook_figures.py), drawn from the archived data where possible. Keep existing numbers stable. Run the public dashboard builder with src on PYTHONPATH to regenerate the static pages and their shared style. The build rejects missing numbers and broken evidence paths. The index and every entry work without JavaScript. Search adds a client-side filter.
