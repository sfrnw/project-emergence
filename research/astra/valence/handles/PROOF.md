# What a flaw does to the Euler number

Aleksandr Safronov, in collaboration with AI

**Setting.** A finite connected simple network has four links at every dot. It is drawn on a closed surface so that every face is a disc. Write V, L and F for the numbers of dots, links and faces, k(f) for the number of sides of face f, and χ = V − L + F for the Euler number of the surface.

**Proposition 1.** The sum of k(f) − 4 over all faces equals −4χ.

**Proof.** Every link is a side of faces exactly twice, so the sides add up to 2L. Four links meet at every dot, so 2L = 4V. Hence the sum is 2L − 4F = 4L − 2L − 4F = 4L − 4V − 4F = −4χ. $\square$

**Corollary.** Suppose that no face has fewer than four sides, as in every two-colorable simple network. If one face is not a square, χ is negative. On a torus or a Klein bottle all faces are squares.

In words, a hole in an otherwise flat closed sheet always changes the kind of surface. The change may come from a small patch. One swap of two nearby links already does it. The sides beyond four add up to 4h with h = −χ. A handle adds two to h and a crosscap adds one.

**Proposition 2.** Let the network be two-colorable, and let no two dots share more than two neighbors. Let s(e) be the number of squares through link e and Q the number of all squares. The curvature part of the energy of the growth law, ten times the sum of squared curvatures, equals 5/8 times the sum of (s(e) − 2)². It is at least 5(V − Q)/2.

**Proof.** The curvature of a link between two dots with four links each, without triangles and pentagons, is t/4 − 1/2 as derived in [the earlier transport calculation](../curvature/PROOF.md), Section 2. Here t is the number of squares through the link, because those squares use different neighbors when no two dots share three. There are no pentagons in a two-colorable network. This gives the first claim. Each square has four links, so the sum of 2 − s(e) is 4V − 4Q. Since x² is at least x for integers x, the second claim follows. $\square$

Q counts all cycles of four links. Some of them run around a narrow handle and are not faces. They lower the energy of narrow necks. V − Q can therefore be smaller than h plus the number of large faces, and even zero. Three of the 140 measured networks have two dots with three common neighbors, so Proposition 2 does not cover them.

**Formal check.** [Handles.lean](Handles.lean) proves Proposition 1 and the corollary from the two counting identities, for any list of faces. The identities themselves, Proposition 2 and the meaning for surfaces are proved here in prose.

**Earlier work.** Proposition 1 is Euler's formula. S. Chen and S. S. Plotkin ([2013](https://doi.org/10.1103/PhysRevD.87.084011)) found handles in the low-energy states of a different graph energy that favors triangles and discussed how the numbers of dots and links limit χ. We make no claim of priority.
