# EXP-080 · Do two walkers change each other's course through the links alone, and does the sheet survive?

1 January 2027 · Aleksandr Safronov, in collaboration with AI

Frozen before this rule runs on any network of EXP-075. In [EXP-078](../../reports/daily/2027-01-01_exp078_technical.md) a walker wrote links that turned a second one. The [review](../../reports/negative_results/adversarial_review_exp078.md) asked for more: both walkers stay, each changes the course of the other through links, a rival keeps its bits on a fixed network, and the sheet stays a sheet. The rule below was built on supplied grids and tried on networks of EXP-074.

## The rule

**Opposite links without coordinates.** Two neighbors of a dot are *opposite* if they share only this dot, and *adjacent* if they share it, exactly one more dot and no link. A dot has a *ring* if it has four neighbors that form two opposite and four adjacent pairs. Its ports 0 to 3 number the neighbors around the ring, so that ports p and p+2 are opposite. That leaves eight equivalent numberings, and none of the results depends on the choice. Every link gets a sign that tells whether the numberings at its two ends turn the same way.

The ports are read once, from the network at the start. From then on links join ports, and a dot keeps its ports whatever they are linked to. This is an extra structure. A dot without a ring is *blind*: it has ports but no opposite ones.

**Walkers.** A walker sits at a dot, heads through a port and has a hand, left or right. One tick:

1. Every walker crosses its link and heads on through the opposite port. At a blind dot it heads back through the port it came from.
2. Take the dot it left and the dot it reached. If both have a ring and no other walker has one of them among its own two dots, the two dots exchange their partners on the walker's hand side.

Every dot keeps its number of links, no walker is lost, and every tick can be undone exactly ([Lemma 0](../../mathematics/proofs/links_or_cells.md)).

**The tied rival.** The same rule, but an exchange is refused if one of the four old or new pairs of partners is more than 3 links apart on the sheet of the start. Its links stay near, so by Theorem A a cell rule with finitely many states on the fixed sheet reproduces it exactly.

## Measurements

The networks are the 96 of EXP-075, 39 closed and 57 open, and a shuffled twin of each with the same degrees as in EXP-072. Ports and hands are drawn at random. Distances between walkers count current links. Distances on the sheet of the start are called original.

* **Alone** (closed sheets, 40 walkers each). L is the length of the walker's closed line. Count after every tick up to 2(L−1) the corners, that is pairs of neighboring ports whose links lie on a cycle of four. A flat sheet of n dots has 4n.
* **Pairs** (400 per network, 60 ticks). Run each walker alone and both together. The course of a walker *changes* at the first tick at which it is at another dot than alone. A pair is *mutual* if both courses change. It is *without contact* if the walkers were never closer than 3 links from the start up to and including the later change. Two walkers can block each other's exchange only at distance 2 or less, so a mutual pair without contact acted through links.
* **Silent partner.** Repeat the pair with one walker that moves but never exchanges.
* **Jump.** The largest original distance that one of the walkers crosses in one tick.
* **Late.** For 20 pairs per closed sheet count corners after 100, 1,000 and 10,000 ticks.

## Criteria

* **H120a, the sheet comes back.** On all closed sheets with two sides every lone walker leaves all 4n corners at ticks L−1 and 2(L−1) and breaks at most 12 in between. In at least 90% of these runs the spectrum of the network at tick L−1 differs from that of the start, so the sheet has another shape.
* **H120b, each changes the other.** Averaged over the 39 closed sheets at least 5% of all pairs are mutual without contact, and at least 1% on 35 sheets or more. Of the pairs in which any course changes within 60 ticks at least 90% are mutual. In at least 99% of the mutual pairs without contact neither course changes up to the later tick if the other walker is silent.
* **H120c, a fixed sheet with near links does worse.** Averaged over the closed sheets a walker jumps more than 3 original links in at least 25% of the pairs. At the later change of the mutual pairs without contact at least 85% of the corners are left on average, and more than with the tied rival on at least 35 sheets.
* **H120d, networks that are not flat.** Averaged over the 57 open networks at least 1% of the pairs are mutual without contact, and fewer than on the closed sheets. On the twins at most 0.1% of the pairs have any change.

Report without gates: closed sheets with one side, the strict surface test after the slip, the share of dots with a ring, the distribution of jumps, mutual pairs under the tied rival, and the late counts.

## What is proved and what is open

* **Proved.** Exact return in time. The first sentence of H120a, by Theorem 1, whenever the links on the hand side of the line lead to ports on no hand side of the same line. That the silent partner has no effect without contact. That the tied rival never jumps more than 3 links. On the infinite grid no cell rule of finite range on the fixed grid follows the walkers (Theorem B). On a finite network a cell rule with unlimited range always can (Theorem C), so no result of this run separates links from bits in principle. A jump of J only sets a price: a cell rule without hidden memory needs range about J.
* **Expected on tori.** Two lines that cross meet again and again, so mutual changes follow for most such pairs. How often they come without contact depends on the size of the sheet.
* **Open.** The share of mutual pairs on the grown shapes, above all on sheets with one side, the state of the sheet at that time, the comparison with the tied rival, and everything on open networks.
* **Development.** On eight shapes of 64 dots from EXP-074 between 6.5% and 22% of the pairs were mutual without contact. A walker jumped more than 3 links in 41% to 93%. At the later change 91% of the corners were left, with the tied rival 73% to 79%. On nine open networks of 64 and 100 dots that had not been selected for quality 0.5% to 7% were mutual without contact. On twins no dot had a ring. The tied rival has as many mutual pairs as the free rule, so mutual action as such does not separate the two.
* **Known to fail.** Two walkers whose lines cross wear the sheet out. On a torus of 110 dots about 90% of the corners were left after 100 ticks, half after 1,000 and a random network after 3,000.

**Power.** On a sheet where the true share is 5%, 400 pairs give fewer than 1% with probability below 1e-5. The bounds lie a factor of 1.3 or more below the development values. Larger sheets may have more pairs without contact.

## Limits fixed in advance

The rule was chosen by us and is not the rule that grew the sheets. Walkers are added by hand. Ports are an extra structure that exists only where the network is flat around a dot. Gliding dislocations in crystals, their slip and Burgers vectors are textbook physics. Lattice gases that change their own geometry are known in one and two dimensions ([Baur, Rabin and Meyer 2005](https://arxiv.org/abs/nlin/0506065), [Klales et al. 2010](https://arxiv.org/abs/1002.4841)). A pass lets a separate reviewer decide about a second REALITY check. It shows no common origin of space and matter.

Seeds come from SeedSequence([80080, 359]). Budget 60 minutes with 3 processes and 10 MB.
