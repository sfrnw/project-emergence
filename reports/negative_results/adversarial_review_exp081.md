# Independent review of EXP-081 | Head-on crashes of lines

1 January 2027 · the theorem stands · several sentences about it do not · OBJECTS stays at 3/4 · 18/28

**Decision.** The theorem and its proof are correct. I veto the sentence that travelers which come apart always go back the way they came. It is false for the dominoes of EXP-076. I also veto the conclusion that a rewind makes the travelers less like particles. Publish after the corrections below.

**Supported sentence.** Under the rule of EXP-076, two lines of three or more dots that overlap head-on and whose ends fit return along their own paths. This is proved for all lengths.

## Does the theorem hold?

Yes. A separate simulator ran lengths 3 to 70 with six starting distances. Every pair that fits became silent at the predicted tick and then showed its past in reverse. No tested pair just outside the condition was silent within 12 ticks.

The proof is sound. With four or three free rows the lines do not yet feel each other. They first do so when at most one free row is left. Silence after three ticks depends on nine columns. If one line is longer than 24, both have at least 21 dots, so nine columns cannot show a left and a right end together. Lengths 20 to 24 contain every difference in length that occurs. The exception for two lines of three is real.

"Nearly level" is not the condition. With an even number of free rows, ends that are exactly level do not fit.

## What about dominoes?

They break the general sentence. Two dominoes that overlap head-on come apart in all six cases, and only one is a rewind.

| Free rows | Offset | Outcome |
|---|---|---|
| odd | 0 | both go back |
| odd | ±1 | both leave sideways |
| even | 0 | both leave sideways |
| even | ±1 | both directions continue in their old columns, two ticks late |

The last row looks like passing through with a delay. The dominoes are identical, so a bounce with a sideways step is an equal reading. In the five cases that are no rewinds, the outcome is the reversed entry seen through a turn or reflection of the grid. That is a symmetry of the run. No silent state occurs, and nobody goes back along the old path. The three clean crossings of EXP-076 are rewinds. Of its nine clean encounters four are rewinds and five are not.

A domino against a line of 3 to 6 dots also rewinds at some offsets. Against 7 to 20 dots no overlapping case came apart within 40 ticks.

Lines can also pass each other side by side. If their columns touch without overlapping, they pass unchanged. So "no line passes another" needs the word overlapping.

## Is a rewind a collision?

It can be read as an elastic bounce. When two equal balls meet head-on without loss, the film of the crash also looks the same backward. In a reversible rule, two lines that return along their own paths with equal delay must have rewound. The two descriptions name one event.

Each line turns around because the other is there. "Nothing is exchanged" is therefore not shown. The rule has no defined momentum, so the study cannot say what was or was not handed over. What is missing is an outcome that changes more than direction, or a quantity that is tracked through the crash. Length serves as a label here. It is a good one, but still a choice.

## What happens when the ends do not fit?

I followed all 2,585 pairs for 100 ticks. Up to reflection and exchange they are 713 cases. None came apart or turned back. Each had at least 3,044 live dots at the end. This supports "still spreading after 100 ticks". It proves nothing about all time or about longer lines.

## Do the other numbers hold?

* **The sheets.** All rewinds are real, but the 172,544 placements count each start four times, once from each end of each line. I counted eight of the 39 sheets directly and found every start exactly four times. There are 43,136 different starts.
* **The 4,096 rules.** An exact recount gives 15,232 rewinds and 1,024 crossings in which both lines turn, as reported. The five combinations are all except 4 with 5, which the report should say.
* **What the report leaves out.** In the same five combinations 6,144 further head-on runs of overlapping lines also end with both lengths. There each line continues as if the other were absent. In the cases I followed in detail the two simply lie on top of each other for a moment. So "16,256 runs ended with both lengths again" is not the full count, and passing through does occur under other rules.
* **Changed lengths.** I confirm them in a sample of 64 rules. A crossing of 2 and 4 can leave 3 and 3. This is the most promising lead in the study, because there something does change hands.

## Earlier work

Vlasov (arXiv:2312.13034) is the nearest source on lines in such rules. I read only the abstract, which mentions logic gates but neither lines nor head-on crashes. The statement about his moving lines needs a check against the full text. The retracing itself is classical for reversible maps. The billiard-ball model of Fredkin and Toffoli and the rule Critters of Toffoli and Margolus are the natural comparisons for collisions in reversible rules. I did not open those papers. My short search found no earlier version of the condition on the ends. That is weak evidence of novelty.

## The ledger

OBJECTS stays at 3/4. The third check asked whether straight travel needs hidden coordinates or a supplied lattice. Who is who after a crash was not part of it, and the earlier review already called that question open. EXP-081 does not weaken the credit. It does not support the fourth check either, since the rule is chosen by us, the links do not change and every proved outcome only reverses direction.

## Sentences I reject

Travelers that come apart always go back the way they came. All clean collisions are rewinds. Nothing is exchanged. Our travelers are less like particles than we had hoped. Nearly level ends suffice. The dots keep spreading forever. There are 172,544 places.

## What would count

Follow the rules in which a crash changes lengths. Register which quantity is kept, predict the outgoing lengths from the incoming ones, and test the prediction on grown sheets against rules in which lines pass through each other.
