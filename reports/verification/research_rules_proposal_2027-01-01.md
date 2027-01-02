# Proposed release rules for research and the journal

Discussion record, 1 January 2027. The three decisions below were approved and incorporated into the repository skills. Publication authority is unchanged.

- Show the latest five entries and a separate topical selection on both home and README.
- Make a paper decision for every proof, summarize daily and review delays after 48 hours.
- Keep all three research maps current. Preserve historical reports.

## Findings at db141b7

The review compared the project setup, research handovers, paper, attribution, editorial, visualization and skill discussions with the repository. Private messages and operational identifiers are excluded. The checks concern the Git tree. A deployed site can lag the tree.

| Reader or research request | Evidence of drift | Proposed responsibility |
| --- | --- | --- |
| Make the newest findings clear on the front page and keep an ascending archive | [Archive](../../docs/notebook/index.html) links 1 through 101. [Home](../../docs/index.html) references only 55, 60, 75 through 81 and 101 by number. Its issue number advances independently of its older selections. An EXP-048 result still says “Latest milestone”. | The journal builder reads the same records for both lists. A separate editor selection keeps useful older examples visible. |
| Show the result in language a teenager can follow, with a way to inspect the evidence | The [UI skill](../../.agents/skills/print-magazine-ui/SKILL.md) and [agent guide](../../AGENTS.md) already cover much of this. The [research skill](../../.agents/skills/autoresearch/SKILL.md) still specifies a different paper color and its completion list omits the notebook. [Audit](notebook_audit_2027-01-01.md) documents examples of captions and claims drifting apart. | Use the UI skill as the single style reference. Include a plain question, answer, limit, direct evidence, and an informative figure where useful. Check motion, labels, recorded endpoints, mobile readability and links. |
| Keep mathematical results in readable scientific PDFs with proper attribution and formal checks | The last new numbered PDF was XIII on 29 December (7626105). Repairs and source updates continued through 1 January. A [traveler draft](../../mathematics/papers/drafts/travelers_of_reversible_counting_rules.pdf) exists. The [paper catalog](../../mathematics/papers/README.md) ends at XIII. [Lean review](../negative_results/adversarial_review_lean_travelers.md) covers four modules, including two new results. Formal verification alone cannot certify the prose. | Track each reviewed mathematical result through a visible paper decision and each paper through a separate editorial check. |
| Keep present-tense statements consistent | [State](../../RESEARCH_STATE.md) gave 28 at the top and 26 with 15 modules below. [Lean](../../mathematics/lean/README.md) gives 102 statements in 19 modules. The 80 statements in 13 published papers are a narrower population. | Count results, Lean declarations, modules and published coverage separately. Validate both the header and body, including README, guide, notebook, banner and dashboard. |
| Explain prior art, original contributions and what is open | [Map](../../mathematics/FOUNDATIONAL_THEOREMS_MAP.md), [roadmap](../../ROADMAP.md) and [questions](../../OPEN_QUESTIONS.md) date to 23 December. The questions still have Session 1 statuses. The [verification introduction](README.md) is a dated Session 17 study with a historical score. | Assign current or historical status to each index. Update live rows from evidence. Preserve old reports and reviews and link to current successors from a separate index. |

## Proposed additions to the research cycle

1. **Start from the shared revision.** Identify the latest published issue, last reviewed evidence, outstanding corrections and manuscripts, and any reserved work. Preserve existing specification locks, independent checks, skeptical review and credit rules.
2. **Close each study explicitly.** Record the claim, size and denominator, strongest failed comparison, review, archive, and consequence for the open question. Record an issue number assigned by the lead or a reason to defer coverage. Link later corrections in both directions through editable indexes. Preserve frozen material.
3. **Maintain a journal front page.** Automatically show the five latest numbered records newest first on the home page and in the README. Keep separate topic selections and the complete ascending archive. Validate the exact newest set, sequence, destinations and short summaries against the source records. Distinguish a recent issue from a historical milestone.
4. **Account for every reviewed proof.** Assign a paper, an update to an existing paper, or a documented reason to defer or exclude. List drafts separately with date, scope, next review and blocker. For each publication check primary references, prior-art labels, the correspondence between manuscript and Lean statements, assumptions, typography and missing glyphs. Rebuild and compare the individual PDF, collection, catalog and public links. A draft stays a draft until its publication review passes.
5. **Account for time without manufacturing a result.** At the end of each active day, list pending papers and unresolved editorial work in the handover. Flag two days without a paper decision for review. A decision can explain why publication should wait. No automatic numbering, promotion or publication.
6. **Keep a single current inventory.** Reconcile affected topics in the roadmap, open questions, theorem map, state, log, next session, hypothesis registry, knowledge graph, reports, paper catalog and public surfaces. Mark dated material as historical in navigation. Preserve historical numbers. Do not refresh dates merely to satisfy a timer.
7. **Check the merged tree.** Rebuild after integration. Check links, figures, PDF rendering, proof counts, newest issues, current scientific claims and tests. Log the exact revision and any checks still pending. Separate local completion, merge and live deployment. Only the designated publisher releases.

## Routing after agreement

The [research skill](../../.agents/skills/autoresearch/SKILL.md) owns entry and completion checks. The [paper skill](../../.agents/skills/theorem-papers-lean4/SKILL.md) owns manuscript and formal verification. The UI skill owns presentation and rendering. The agent guides point to these owners.
