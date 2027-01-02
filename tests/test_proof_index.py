"""Prevent missing links or a paper's audit being credited to the wrong argument."""
from collections import Counter
import re

from emergence import proof_index as index

ROOT = index.ROOT


def test_catalog_completeness_and_links():
    rows = index.catalog()
    assert len({r.key for r in rows}) == len(rows)
    assert len({r.note for r in rows}) == len(rows)
    notes = {ROOT/r.note for r in rows}
    for base, pattern in [("mathematics/proofs", "*.md"), ("mathematics/derivations", "*.md"),
                          ("research", "**/PROOF.md")]:
        assert set((ROOT/base).glob(pattern)) <= notes
    assert {ROOT/r.local for r in rows if r.local} == set((ROOT/"research").rglob("*.lean"))
    for r in rows:
        for _, name in r.links():
            assert (ROOT/name).is_file(), name
        for name, anchor in r.statements.items():
            source, line = anchor.split("#L")
            text = (ROOT/source).read_text(encoding="utf-8").splitlines()[int(line)-1]
            assert name.split(".")[-1] in text
    assert {ROOT/r.pdf for r in rows if r.pdf and r.paper != "draft"} == set(
        (ROOT/"mathematics/papers").glob("paper_*.pdf"))
    assert {ROOT/r.pdf for r in rows if r.paper == "draft"} == set(
        (ROOT/"mathematics/papers/drafts").glob("*.pdf"))


def test_every_audited_statement_assigned_once():
    rows = index.catalog()
    names = re.findall(r"^#print axioms (\S+)", (ROOT/"mathematics/lean/CheckAxioms.lean")
                       .read_text(encoding="utf-8"), re.M)
    assert Counter(names) == Counter(s for r in rows for s in r.statements)
    totals = Counter()
    for r in rows:
        if r.paper and r.paper != "draft":
            totals[r.paper] += len(r.statements)
    assert totals == {n: int(p["lean_count"]) for n,p in index.paper_specs().items()}
    assert len(next(r for r in rows if r.key == "bits_count_squares").statements) == 3
    assert len(next(r for r in rows if r.key == "all_to_all_emergent_locality_theorem").statements) == 5
    collision = next(r for r in rows if r.key == "head_on_lines_rewind")
    assert collision.paper == "XIV" and collision.category == "none"
    assert any(r.paper == "draft" for r in index.related(107))
    assert any(r.local.endswith("/Handles.lean") for r in index.related(99))


def test_refresh_and_entry_links():
    notes = index.records()
    page = (ROOT/"docs/proofs/index.html").read_text(encoding="utf-8")
    assert page == index.html(notes)
    assert index.coverage() in page
    assert index.coverage() in index.markdown(notes)
    assert (ROOT/"mathematics/README.md").read_text(encoding="utf-8") == index.markdown(notes)
    assert 'href="proofs/index.html"' in (ROOT/"docs/index.html").read_text(encoding="utf-8")
    assert index.UNLINKED == {n for n,_,_ in notes if not index.related(n)}
    assert all(1 <= n <= len(notes) for r in index.catalog() for n in r.entries)
    for n,_,_ in notes:
        record = (ROOT/f"docs/notebook/{n:03}.html").read_text(encoding="utf-8")
        assert index.sidebar(n) in record
        for r in index.related(n):
            assert f'../proofs/index.html#{r.key}"' in record and f'id="{r.key}"' in page
    assert not re.search(r"@[A-Z]+@", page)


def test_paper_and_lean_routes():
    from os.path import normpath
    review = ROOT / index.ROUTES
    assert {r.key for r in index.gaps()} <= index.decisions().keys()
    for plans in index.decisions().values():
        assert len(plans) == 2 and all(plans)
    for path in re.findall(r"\]\(([^)]+)\)", review.read_text(encoding="utf-8")):
        if "://" not in path:
            assert (index.ROOT / normpath(review.parent / path)).is_file(), path
