# Two lines whose ends fit rewind after a head-on crash

Status: [DERIVED], finite check by computer, [reviewed](../../reports/negative_results/adversarial_review_exp081.md).

## Setting

The rule is that of [EXP-076](../../reports/daily/2026-12-31_exp076_technical.md). On the square grid let c be the number of live dots among the eight around a dot. Then next = R(now) XOR previous, where R(now) is 1 at a dead dot with c in {2, 3, 5, 6, 7} and 0 elsewhere.

A **line** of length L ≥ 2 has L live dots side by side now and the L dots behind them live one tick ago. It moves one row per tick.

*Why every length moves.* The dots in front of the line see three live dots, or two at the ends, so they are born. The dots next to the front see one and stay dead. The dots behind see two or three and were live, so they end dead. The line itself is live now and dead before, hence dead next.

Two lines of lengths a and b move toward each other along columns. Let l be the distance from the left end of the first to the left end of the second, and r the same for the right ends, so r = l + b − a. Let f be the number of free rows between the two lines at some tick before they feel each other. Its parity does not change, since f falls by two per tick.

## Theorem

*Let a, b ≥ 3, and let a and b not both be 3. Suppose that*

* *f is even and l and r both lie in {−2, −1, 1, 2}, or*
* *f is odd and l and r both lie in {−1, 0, 1}.*

*Then the run meets a silent state, R(now) = 0, and from there it shows its whole past in reversed order. Both lines go back exactly the way they came, each with its own length. For a = b = 3 the statement holds with the same set for even f, and with l in {−2, −1, 1, 2} for odd f.*

*Proof.* A silent state makes the next state equal to the previous one, and then the run retraces its history ([Theorem 2 there](when_history_runs_backward.md)). So it remains to find the silent state.

Start at f = 4 or f = 3, before the lines feel each other. The [program](../../experiments/EXP-081/collisions.py) runs all pairs with lengths from 3 to 24 that satisfy the conditions, 515 in number. In each the state after three ticks is silent, or after two ticks in two cases with a = b = 3.

Now let a pair have a longer line. Since |l|, |r| ≤ 2, both lines are then longer than 19. Whether column x of the state after three ticks is silent depends only on the columns x − 4 to x + 4 of the start. Nine columns cannot hold both the left and the right ends. They show only left ends, only right ends, or no end at all. The same nine columns occur in a checked pair with the same l, the same r and both lengths between 20 and 24. There they are silent. So every column is silent. ∎

## What happens otherwise

For lengths 3 to 12 we also ran the 2,585 overlapping pairs that break the conditions. None rewinds. After 14 ticks each has more live dots than the two lines together. The review followed them for 100 ticks and none came apart. We do not know their later fate. Lines whose columns touch without overlapping pass each other unchanged.

## On sheets

Let a closed sheet look like the grid on the region that the run uses, including one layer around it. Then the run on the sheet is the run on the plane. On the 39 sheets of EXP-075 there are 172,544 placements of lengths 3 and 4 with such room, which is 43,136 different starts read from four sides. All rewind.

## What it means for identity

Two lines of different length can be told apart after the crash. The longer one comes back on the side it came from. In the cases of the theorem neither passes through the other. Only the directions are reversed, as bent links do with [a single domino](../../reports/verification/lost_076.py).

The theorem leaves out dominoes. Two of them can also leave sideways or continue in their old columns.

## Earlier work

A. Yu. Vlasov ([arXiv:2312.13034](https://arxiv.org/abs/2312.13034)) describes moving lines of any length from three in related reversible rules and uses collisions for logic gates. Runs that retrace after a silent state are classical, see [the note on reversal](when_history_runs_backward.md). We found no earlier version of the condition on the two ends in a short search.
