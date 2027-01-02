"""Link notebook observations, written arguments, papers and exact Lean statements."""
import ast
from collections import Counter
import csv
from dataclasses import dataclass
from functools import lru_cache
from html import escape as h
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
GH = "https://github.com/sfrnw/project-emergence/blob/main/"
MATH = ROOT / "mathematics"
FIELD = "research/astra/valence/"
ROUTES = "reports/verification/proof_routes_2027-01-02.md"


@lru_cache(maxsize=1)
def decisions():
    sections = (ROOT / ROUTES).read_text(encoding="utf-8").split("\n## ")[1:]
    return {s.splitlines()[0]: [line.split("** ")[1] for line in s.splitlines()
                               if line.startswith(("**Paper.** ", "**Lean.** "))] for s in sections}
TOPICS = ("Metric", "Space", "Locality", "Time", "Objects", "Scale", "Reality")
# Explicit review of entries with no separately linked proof. New entries
# need either a subject link in evidence.psv or a decision here.
UNLINKED = {5, 6, 7, *range(9, 33), 35, 37, 43, 52, 53, 54, 55, 57, 58, 83, 84, 89, 93, 98, 102}


@lru_cache(maxsize=1)
def paper_specs():
    source = (MATH / "papers/build_proof_pdfs.py").read_text(encoding="utf-8")
    spec, = [node for node in ast.parse(source).body if isinstance(node, ast.AnnAssign)
             and getattr(node.target, "id", "") == "PAPERS_SPEC"]
    return {row["num"]: row for row in ast.literal_eval(spec.value)}


@dataclass
class Result:
    key: str
    topic: str
    title: str
    note: str
    paper: str
    pdf: str
    statements: dict
    local: str
    entries: list
    scope: str

    @property
    def publication(self):
        if self.paper == "draft":
            return "Draft under revision"
        return f"Paper {self.paper}" if self.paper else "No paper linked"

    @property
    def lean(self):
        if self.statements:
            return f"Lean library · {len(self.statements)}"
        return "Separate Lean file" if self.local else "No Lean linked"

    @property
    def category(self):
        return "library" if self.statements else "separate" if self.local else "none"

    def links(self):
        yield "Written argument", self.note
        if self.pdf:
            yield self.publication + " · PDF", self.pdf
            if self.paper == "draft":
                yield "Draft review", "reports/negative_results/adversarial_review_paper15.md"
            else:
                yield "Manuscript", self.pdf.replace("papers/", "papers/manuscripts/")[:-3]+"md"
        if self.local:
            yield "Separate Lean file", self.local
        for path in sorted({p.split("#")[0] for p in self.statements.values()}):
            yield Path(path).name, path


def checked_statements():
    audit = (MATH / "lean/CheckAxioms.lean").read_text(encoding="utf-8")
    names = re.findall(r"^#print axioms (\S+)", audit, re.M)
    if len(set(names)) != len(names):
        raise ValueError("Duplicate statement in the Lean audit")
    modules = {}
    for name in names:
        _, module, declaration = name.split(".")
        path = f"mathematics/lean/EmergenceProofs/{module}.lean"
        if module not in modules:
            text = (ROOT/path).read_text(encoding="utf-8")
            modules[module] = {m[1]: i for i, line in enumerate(text.splitlines(), 1)
                               if (m := re.search(r"\b(?:theorem|lemma)\s+(\w+)", line))}
        yield name, f"{path}#L{modules[module][declaration]}"


@lru_cache(maxsize=1)
def catalog():
    specs = paper_specs()
    audited = dict(checked_statements())
    results = []
    with (MATH / "evidence.psv").open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="|"):
            key = row["source"]
            local = ""
            if key.startswith("v/"):
                folder = key[2:]
                prefix = FIELD + (folder + "/" if folder != "valence" else "")
                note = prefix + ("REPORT.md" if folder == "torus" else "PROOF.md")
                files = list((ROOT / prefix).glob("*.lean"))
                if files:
                    file, = files
                    local = file.relative_to(ROOT).as_posix()
            elif key == "tree":
                note = "mathematics/derivations/ising_tree_distance_theorem.md"
            else:
                note = f"mathematics/proofs/{key}.md"
            paper = row["paper"]
            pdf = ""
            if paper == "draft":
                pdf = "mathematics/papers/drafts/moving_links_and_fixed_cells.pdf"
            elif paper:
                pdf = "mathematics/papers/" + specs[paper]["file"][:-2] + "pdf"
            statements = {}
            for part in row["modules"].split():
                module, _, group = part.partition(":")
                matches = {name: url for name, url in audited.items() if name.split(".")[1] == module
                           and (not group or name.split(".")[2].startswith("square_") == (group == "square"))}
                if not matches or group not in ("", "square", "other"):
                    raise ValueError(part)
                statements.update(matches)
            results.append(Result(key.replace("/", "-"), row["topic"], row["title"], note,
                                  paper, pdf, statements, local, list(map(int,row["entries"].split())),
                                  row["scope"]))
    if Counter(s for r in results for s in r.statements) != Counter(audited.keys()):
        raise ValueError("Each audited Lean declaration needs exactly one result")
    for num, spec in specs.items():
        names = [name for r in results if r.paper == num for name in r.statements]
        modules = {name.split(".")[1] for name in names}
        if len(names) != int(spec["lean_count"]) or modules != set(re.findall(r"(\w+)\.lean", spec["lean"])):
            raise ValueError(f"Check formal scope for paper {num}")
    return sorted(results, key=lambda r: (TOPICS.index(r.topic), r.title))


def related(n):
    return [r for r in catalog() if n in r.entries]


def sidebar(n):
    rows = related(n)
    if not rows:
        return ('<h3>Proofs &amp; papers</h3><p>No separate paper or Lean proof is linked to this entry. '
                'See the reports and review below.</p><a href="../proofs/index.html">Browse all proofs →</a>')
    items = []
    for r in rows:
        path = r.local or next(iter(r.statements.values()), "").split("#")[0]
        paper = f'<a href="{GH}{r.pdf}">{r.publication}</a>' if r.pdf else r.publication
        lean = f'<a href="{GH}{path}">{r.lean}</a>' if path else r.lean
        items.append(f'<li><a href="../proofs/index.html#{r.key}"><strong>{h(r.title)}</strong></a>'
                     f'<br>{paper} · {lean}<br>{h(r.scope)}</li>')
    return '<h3>Related proofs</h3><ul>' + "".join(items) + '</ul><p>These links cover the named arguments. Runs have separate evidence below.</p>'


def overview():
    rows = catalog()
    total = sum(len(r.statements) for r in rows)
    inside = sum(len(r.statements) for r in rows if r.paper and r.paper != "draft")
    return (f"The {len(paper_specs())} published papers cover {inside} of the {total} statements "
            f"in the Lean library. The other {total-inside} are in proof notes. "
            f"{sum(bool(r.local) for r in rows)} separate Lean files sit outside that count.")


def coverage():
    notes = [r for r in catalog() if r.note.startswith("mathematics/proofs/")]
    counts = Counter((r.paper not in ("", "draft"), bool(r.statements)) for r in notes)
    return (f"Of {len(notes)} main proof notes, {counts[True, True]} link to both a published paper "
            f"and library statements, {counts[True, False]} to a paper only, "
            f"{counts[False, True]} to the library only and {counts[False, False]} to neither. "
            "A link can cover just part of a note. Drafts are counted as unpublished.")


def gaps():
    return [r for r in catalog() if r.note.startswith("mathematics/proofs/")
            and r.paper in ("", "draft") and not r.statements]


def records():
    from emergence.build_notebook import sources
    return [(r["n"], r["title"], sources(r["n"])[2])
            for f in sorted((ROOT/"reports/notebook").glob("[0-9]*.json"))
            for r in json.loads(f.read_bytes())]


def markdown(notes):
    lines = ["# Find a proof, a paper or a Lean statement", "",
             "[Search the web edition](https://sfrnw.github.io/project-emergence/proofs/) · "
             "[By notebook entry](#by-notebook-entry) · [Paper decisions](../reports/verification/paper_decisions.md) · "
             "[Theorem map](FOUNDATIONAL_THEOREMS_MAP.md) · [Lean audit](lean/CheckAxioms.lean)", "",
             overview(), "",
             coverage(), "",
             f"The {len(catalog())} indexed results include background arguments, parts of papers and research notes. "
             "The [credited theorem count](../assets/progress.json) uses a separate unit.", "",
             "Read the scope before using a proof. One theorem can need several Lean statements. "
             "A paper can include a calculation checked only by a finite test. Related mathematics "
             "does not certify an experimental outcome. A missing link means no matching source is indexed here.", "",
             "<details><summary>Main proof notes without a published paper or library proof</summary>", ""]
    for r in gaps():
        lines.append(f"- [{r.title}](../{r.note}) · {r.publication}")
        if r.key in decisions():
            lines.append(f"  - [Paper and Lean decisions](../{ROUTES}#{r.key}) · " + " ".join(decisions()[r.key]))
    lines.extend(["", "</details>", ""])
    for topic in TOPICS:
        lines.extend([f"## {topic}", "", "| Written argument | Paper | Lean | What it covers |",
                      "| --- | --- | --- | --- |"])
        for r in catalog():
            if r.topic != topic:
                continue
            paper = f"[{r.publication}](../{r.pdf})" if r.pdf else r.publication
            lean = " · ".join(f"[{label}](../{p})" for label,p in r.links() if p.endswith(".lean"))
            lean = r.lean + (" · " + lean if lean else "")
            lines.append(f"| [{r.title}](../{r.note}) | {paper} | {lean} | {r.scope} |")
        lines.append("")
    lines += ["## By notebook entry", "", "| Entry | Related mathematics |", "| --- | --- |"]
    for n,title,ref in notes:
        links = "<br>".join(f"[{r.title}](../{r.note}) · {r.publication} · {r.lean}" for r in related(n))
        title = title.replace("|", "&#124;")
        lines.append(f"| [№ {n} · {title}](https://sfrnw.github.io/project-emergence/notebook/{n:03}.html) "
                     f"({ref}) | {links or 'No separate paper or Lean proof linked'} |")
    lines += ["", "## Exact statements by result", ""]
    for r in catalog():
        if r.statements:
            lines.extend([f"### {r.title}", ""])
            lines.extend(f"- [{name}](../{path})" for name,path in r.statements.items())
            lines.append("")
    lines.append("Update [the source table](evidence.psv) and run the dashboard builder to refresh both editions.")
    return "\n".join(lines)+"\n"


def result_html(r, notes):
    refs = {n: (title, ref) for n, title, ref in notes}
    words = [r.topic, r.note, r.local, r.pdf, paper_specs().get(r.paper, {}).get("topic", "")]
    readers = []
    for n in r.entries:
        title, ref = refs[n]
        words.extend((title, ref))
        readers.append(f'<a href="../notebook/{n:03}.html" title="{h(title)}">№ {n}</a>')
    links = "".join(f'<a href="{GH}{path}">{label} ↗</a>' for label, path in r.links())
    exact = ""
    if r.key in decisions():
        paper_plan, lean_plan = decisions()[r.key]
        exact = (f'<details><summary>Paper and Lean plans</summary><p>{h(paper_plan)}</p>'
                 f'<p>{h(lean_plan)}</p><a href="{GH}{ROUTES}#{r.key}">Review and limits ↗</a></details>')
    if r.statements:
        names = "".join(f'<a href="{GH}{path}">{h(name)}</a>' for name,path in r.statements.items())
        exact = f'<details><summary>Exact statements ({len(r.statements)})</summary>{names}</details>'
    pub = "draft" if r.paper == "draft" else "published" if r.paper else "none"
    paper = f"<b>{r.publication}</b>" if r.paper else r.publication
    status = f"<b>{r.lean}</b>" if r.category != "none" else r.lean
    numbers = " ".join(map(str, r.entries))
    return f"""<article id="{r.key}" class="result" data-paper="{pub}" data-lean="{r.category}"
 data-words="{h(' '.join(words))}" data-entries="{numbers}" data-number="{r.paper}">
<div><h3><a href="#{r.key}">{h(r.title)}</a></h3><p>{h(r.scope)}</p>
<div class="readers">{' '.join(readers)}</div></div>
<div><p class="status">{paper} · {status}</p>
<div class="result-links">{links}</div>{exact}</div></article>"""


def html(notes):
    sections = []
    for topic in TOPICS:
        articles = "\n".join(result_html(r, notes) for r in catalog() if r.topic == topic)
        sections.append(f'<section id="{topic}"><h2>{topic}</h2>\n{articles}\n</section>')
    topics = "".join(f'<a href="#{t}">{t}</a>' for t in TOPICS)
    template = (ROOT/"reports/notebook/proofs.html").read_text(encoding="utf-8")
    directory = json.dumps(notes, ensure_ascii=False).replace("<", "\\u003c")
    missing = "".join(f'<li><a href="#{r.key}">{h(r.title)}</a> · {r.publication}</li>' for r in gaps())
    return (template.replace("@GH@", GH).replace("@OVERVIEW@", overview())
            .replace("@NOTES@", directory).replace("@COVERAGE@", coverage()).replace("@GAPS@", missing)
            .replace("@TOPICS@", topics).replace("@ROWS@", "\n".join(sections)))


def build():
    catalog.cache_clear()
    decisions.cache_clear()
    paper_specs.cache_clear()
    notes = records()
    linked = {n for r in catalog() for n in r.entries}
    if linked & UNLINKED or linked | UNLINKED != {n for n, _, _ in notes}:
        raise ValueError("Check proof links for each new notebook entry in evidence.psv or UNLINKED")
    out = ROOT/"docs/proofs"
    out.mkdir(exist_ok=True)
    (out/"index.html").write_text(html(notes), encoding="utf-8")
    (MATH/"README.md").write_text(markdown(notes), encoding="utf-8")
