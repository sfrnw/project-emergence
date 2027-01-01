# EXP-078 · Can matter move only by changing links, and can the changed links turn other matter?

31 December 2026 · Aleksandr Safronov, in collaboration with AI

Frozen before this rule runs on any network of EXP-075. In [EXP-076](../../reports/daily/2026-12-31_exp076_technical.md) a pattern crossed sheets that had wired themselves, and the sheets did not react. Here one reversible rule changes dots and links together. It has run on supplied square grids and on networks of EXP-074. The 96 networks of EXP-075 (39 closed sheets, 57 open) serve as fresh data.

## The rule

Every dot is live or dead. One tick has two halves.

1. **Dots.** Let n be the number of live linked neighbors. The next state is next = (dead now and n = 3, or live now and n = 0) XOR previous.
2. **Links.** Call a dot *dark* if it is dead at both of the last two ticks, *born* if it is live only now, *gone* if it was live only one tick ago. A pair of dots is *movable* if it is dark-born, dark-gone or born-born. Every movable pair with at least one common neighbor toggles its link: a link is removed, a missing link is added. Common neighbors count only over links between dots that are not a movable pair.

The rule reads links and dot states only. The second half never changes the links it reads, so applying it twice changes nothing. Undoing it and then the first half runs the whole history backward exactly.

**The walker.** Take a square v, a, w, b with v and w at opposite corners. The start is v live one tick ago, a and b live now. On a square grid the walker is at w, with the next two dots a', b' beyond w live, after 8 ticks. In between up to six links are added at a time, and all of them disappear again except one. That one joins a and b and stays. We call it a **mark**. A walker thus moves one square along the diagonal in 8 ticks and leaves one mark per square.

**The straight course.** From (v; a, b) the next place is (w; b', a'), where w is the other common neighbor of a and b, b' lies straight on from b through w and a' straight on from a through w. Straight on means sharing only the middle dot, as in EXP-076. A *step* is complete if exactly the predicted three dots are live at the predicted tick.

## How the rule was found

A rule of this family has 30 free entries: 17 for the dots, 9 for the kinds of pairs and 4 for the number of common neighbors. For a given start we followed all of them on a grid by branching only on entries that are read. Among light movers that leave marks we tried 40 settings of the unread entries each and sent a second walker across an old trail. In most rules the network then fills with links. This walker was the one that always turned back. Its 12 unread entries are zero for the dots and one for four or more common neighbors, which gives "at least one". The rule was chosen by us.

## Measurements

**Alone.** On every network and on a shuffled twin of it (same degrees, made as in EXP-072) start one walker from every place, for 320 ticks. Count complete steps in a row.

**Rivals.** *Frozen links*: the same dot rule without the second half. *Scattered changes*: the same dot rule, and in every tick as many toggles as the second half would make, at random pairs that share a neighbor (40 starts per closed sheet, 8 ticks).

**Writer and reader.** On each closed sheet draw 12 writers that complete 4 steps alone. Run each for 4 steps, then take its three dots away and keep the links. Readers are all starts whose three dots are neither ends of a mark nor linked to one. Let L be the smaller of 12 and the number of steps the reader completes on the unmarked sheet. From the course on the unmarked sheet we predict, for the first step k < L at which it applies:

* *cross*: a mark joins v and v', or a and b', or b and a' of steps k and k+1. In words, a mark joins a dot of the course with the dot diagonally ahead. Prediction: the reader leaves its unmarked history at tick 8k−2 or 8k+6 and goes back.
* *along*: a mark joins a and b of step k. Reported only.
* *free*: neither. Prediction: the history equals the unmarked one before tick 8L−2.

A reader *goes back* if 48 ticks after it left its history all its live dots were lit before that tick or belong to the seven places behind its start. A run *melts* if more than 12 dots are live or a dot has more than 40 links.

The same readers also run with equally many marks at random squares instead of the writer's.

## Criteria

* **H119a, links carry the walker.** On all 39 closed sheets every start completes at least 3 steps. With frozen links no walker lights a fourth dot on any of these sheets. With scattered changes at most 5% complete one step.
* **H119b, written links turn the reader.** At least 99% of the cross readers go back at a predicted tick. At least 99% of the free readers stay on their history. At most 1% of all readers of the writer's marks melt. At least 30 sheets have 100 cross readers or more.
* **H119c, networks that are not flat.** Averaged over the 57 open networks at least 20% of the walkers complete 3 steps, and at most 2% on the twins of all 96 networks. At least 95% of all walkers on the open networks do not melt.

Report without gates: two walkers at once on closed sheets (100 random pairs each, 320 ticks) with the share that melts, the random marks, the along readers, the links left changed, and exact return of dots and links when the run is played backward.

## What is known in advance

* **Frozen links.** With dead dots born only from three live neighbors, the start (v; a, b) never lights a fourth dot unless some dot is linked to all three. This is certain without triangles.
* **Plane.** On the infinite grid a finite check settles the walk and the eight ways to cross a trail. What the run adds is whether the narrow grown sheets offer the room, and what happens where they do not.
* **Development.** On 18 closed sheets of 64 dots in EXP-074 the shortest run was 4 steps. 3,034 of 3,037 cross readers went back and 2,742 of 2,742 free readers kept their history. No run melted. Random marks turned readers as well (2,419 of 2,459). On 36 open networks of 100 dots 48% completed 3 steps and 0.2% melted, on twins none did. Scattered changes gave 0 steps in 1,900 starts. Two walkers at once melted in about 70% of the pairs on sheets of 64 dots.

**Power.** If the development rates hold, H119a and H119b pass almost surely, because one sheet provides hundreds of readers. The open networks of EXP-074 and EXP-075 come from different schedules. The bound of 20% leaves a factor of two.

## Limits fixed in advance

The rule for the walker differs from the rule that grew the sheets. The writer's dots are removed by hand, because two walkers on such small sheets usually touch. The rule conserves neither links nor degrees. Meetings of live dots often fill the network with links. A pass supports the sentence "matter and links act on each other under one reversible rule". It is no model of gravity and no common origin of space and matter.

Seeds come from SeedSequence([78078, 353]). Budget 60 minutes with 7 processes and 20 MB.
