"""Checks for the Grok-audit Librarian breaks (Dec 31, 2026):
D3-D6. The Librarian had no test suite (the audit's finding);
this file is the small one the fix pass adds.

D3: project .py files were never indexed -- walk_text_files
    only yielded TEXT_EXTS, which has no .py, while the
    manifest claimed ai-agent-project was walked (.md/.py).
D4: the 5 MB per-file cap was bypassed on the conversation
    roads -- gather_conversation/gather_live read directly.
D5: is_sensitive() checked the file name only -- a
    secrets/config.json or oauth_tokens.json was indexed
    verbatim.
D6: build() overwrote the live index in place (a crash
    mid-build corrupts the only index), and --shelf forge
    --speaker you exited 2 with a false "predates speaker
    tagging" error (the shelf filter emptied the conversation
    shelf before the speaker check ran).

EVERYTHING here runs on scratch trees with HOME / HERE /
INDEX_PATH / MANIFEST_PATH patched to temp dirs. The live
index is never read for content and never rebuilt.

Run: python3 librarian2_checks.py
"""
import contextlib
import importlib.util
import inspect
import io
import json
import sys
import tempfile
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "librarian2", str(Path(__file__).resolve().parent
                      / "librarian2.py"))
lib = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lib)

C = 0


def check(name, cond):
    global C
    C += 1
    if not cond:
        print(f"FAIL {name}")
        sys.exit(1)
    print(f"  ok {name}")


def fresh_stats():
    return {"files": {}, "skipped_sensitive": 0,
            "skipped_unreadable": 0}


class patched:
    """Temporarily point the module's roads at a scratch tree."""

    def __init__(self, **kw):
        self.kw = kw

    def __enter__(self):
        self.old = {k: getattr(lib, k) for k in self.kw}
        for k, v in self.kw.items():
            setattr(lib, k, v)

    def __exit__(self, *exc):
        for k, v in self.old.items():
            setattr(lib, k, v)


def pin_d3():
    with tempfile.TemporaryDirectory() as td:
        home = Path(td) / "home"
        proj = home / "workspace" / "ai-agent-project"
        proj.mkdir(parents=True)
        (proj / "code.py").write_text("# MARKERPY\nVALUE = 1\n")
        (proj / "notes.md").write_text("MARKERMD notes\n")
        teach = home / "workspace" / "teaching"
        teach.mkdir(parents=True)
        (teach / "lesson.py").write_text("# should not index\n")
        (teach / "lesson.md").write_text("lesson\n")
        rn = home / "workspace" / "research_notes"
        rn.mkdir(parents=True)
        (rn / "tool.py").write_text("# should not index\n")
        with patched(HOME=home):
            records, stats = [], fresh_stats()
            lib.gather_projects(records, stats)
        srcs = {r["source"] for r in records}
        check("D3: ai-agent-project .py files are indexed",
              any(s.endswith("code.py") for s in srcs)
              and any(s.endswith("notes.md") for s in srcs))
        check("D3: the pass-through is per-root -- shelves "
              "whose exts are (.md,) gain no .py files",
              not any(s.endswith("lesson.py") for s in srcs)
              and not any(s.endswith("tool.py") for s in srcs))


def pin_d4():
    big = ("[2026-09-19 10:00:00] You: " + "x" * 200
           + "\n\n") * 30000
    small = "[2026-09-19 10:00:00] You: a short message\n"
    with tempfile.TemporaryDirectory() as td:
        home = Path(td) / "home"
        tdir = home / "memory" / "transcripts"
        tdir.mkdir(parents=True)
        src = tdir / "conversation-2026-09-19-first-luci.txt"
        here = Path(td) / "here"
        here.mkdir()
        live = here / "live-conversation.txt"
        with patched(HOME=home, HERE=here):
            src.write_text(big)
            live.write_text(big)
            records, stats = [], fresh_stats()
            lib.gather_conversation(records, stats)
            lib.gather_live(records, stats)
            check("D4: oversized conversation files are "
                  "skipped, and counted as skipped",
                  records == [] and stats["skipped_unreadable"] == 2)
            src.write_text(small)
            live.write_text(small)
            records, stats = [], fresh_stats()
            lib.gather_conversation(records, stats)
            lib.gather_live(records, stats)
            check("D4: under-cap conversation files still "
                  "gather (the honest road is intact)",
                  len(records) == 2)


def pin_d5():
    table = {"secrets/config.json": True,
             "app/oauth_tokens.json": True,
             "x/auth.json": True,
             "home/user/credentials.json": True,
             "a/b/.env": True,
             "x/id_rsa": True,
             "x/id_ed25519": True,
             ".ssh/config": True,
             "aws/.aws/credentials": True,
             "notes/plain.md": False,
             "record/a-day.md": False}
    bad = [p for p, want in table.items()
           if lib.is_sensitive(Path(p)) != want]
    check("D5: sensitivity is judged on every path "
          "component, not just the file name", bad == [])
    with tempfile.TemporaryDirectory() as td:
        home = Path(td) / "home"
        gv = home / "workspace" / "guest-visits"
        (gv / "secrets").mkdir(parents=True)
        (gv / "secrets" / "config.json").write_text(
            '{"marker": "SECRETMARKER"}')
        (gv / ".ssh").mkdir()
        (gv / ".ssh" / "notes.md").write_text("SSHDIRMARKER\n")
        (gv / "plain.md").write_text("a plain guest note\n")
        with patched(HOME=home):
            records, stats = [], fresh_stats()
            lib.gather_guests(records, stats)
        texts = [r["text"] for r in records]
        check("D5: a secrets/ folder's contents are never "
              "indexed, and hidden dirs are not walked",
              not any("SECRETMARKER" in t for t in texts)
              and not any("SSHDIRMARKER" in t for t in texts)
              and stats["skipped_sensitive"] >= 1)
        check("D5: plain files still index",
              any("plain guest note" in t for t in texts))


def pin_d6a():
    check("D6a: build() writes through a temp file and "
          "os.replace", "os.replace" in inspect.getsource(lib.build))
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        idx = root / "index-v2.jsonl"
        sentinel = ('{"text": "old", "source": "s", '
                    '"date": null, "shelf": "record"}\n')
        idx.write_text(sentinel)

        def fake_gather(records, stats):
            for i in range(5):
                records.append({"text": f"rec{i}", "source": "x",
                                "date": None, "shelf": "record"})
        real_dumps = json.dumps
        calls = {"n": 0}

        def boom(*a, **k):
            calls["n"] += 1
            if calls["n"] == 3:
                raise RuntimeError("simulated crash mid-build")
            return real_dumps(*a, **k)
        with patched(INDEX_PATH=idx,
                     MANIFEST_PATH=root / "index-manifest.json",
                     HOME=root / "home", GATHERERS=[fake_gather]):
            lib.json.dumps = boom
            try:
                lib.build()
            except RuntimeError:
                pass
            finally:
                lib.json.dumps = real_dumps
            check("D6a: a crash mid-build leaves the standing "
                  "index whole", idx.read_text() == sentinel)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = lib.build()
            lines = idx.read_text().strip().split("\n")
            check("D6a: a clean build swaps the new index in",
                  rc == 0 and len(lines) == 5
                  and "rec0" in lines[0])
            manifest = json.loads(
                (root / "index-manifest.json").read_text())
            bounds = " ".join(manifest["bounds_and_exclusions"])
            check("D6a: the manifest's stated bounds match "
                  "the code (path-wide credential rule, "
                  "ai-agent-project .md/.py)",
                  "oauth" in bounds and "ai-agent-project "
                  "(.md/.py)" in bounds)


def pin_d6b():
    def run(rows, argv):
        with tempfile.TemporaryDirectory() as td:
            idx = Path(td) / "index-v2.jsonl"
            idx.write_text("".join(json.dumps(r) + "\n"
                                   for r in rows))
            err = io.StringIO()
            with patched(INDEX_PATH=idx):
                with contextlib.redirect_stderr(err), \
                        contextlib.redirect_stdout(io.StringIO()):
                    rc = lib.main(argv)
            return rc, err.getvalue()
    tagged = [{"text": "the anvils are heavy", "source": "conv",
               "date": "2026-12-01", "shelf": "conversation",
               "speaker": "you"},
              {"text": "anvils in the forge ledger",
               "source": "forge", "date": "2026-12-01",
               "shelf": "forge"}]
    rc, _ = run(tagged, ["anvils", "--shelf", "forge",
                         "--speaker", "you"])
    check("D6b: --shelf forge --speaker you on a tagged "
          "index exits 0, no false predates-tagging error",
          rc == 0)
    rc, _ = run(tagged, ["anvils", "--speaker", "you"])
    check("D6b: --speaker you without a shelf filter still "
          "works on a tagged index", rc == 0)
    untagged = [dict(r, speaker=None) if r["shelf"] == "conversation"
                else r for r in tagged]
    rc, err = run(untagged, ["anvils", "--speaker", "you"])
    check("D6b: a genuinely untagged index still gets the "
          "(truthful) predates-tagging error",
          rc == 2 and "predates speaker tagging" in err)


def pin_end_to_end_build():
    """A real build() over a scratch home: the D3/D5 roads
    land in an actual index, built atomically, live index
    untouched."""
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        home = root / "home"
        proj = home / "workspace" / "ai-agent-project"
        proj.mkdir(parents=True)
        (proj / "code.py").write_text("# E2EPYTHON\nVALUE = 2\n")
        (home / "MEMORY.md").write_text("E2EPILE words\n")
        idx = root / "index-v2.jsonl"
        with patched(HOME=home, HERE=root / "here",
                     INDEX_PATH=idx,
                     MANIFEST_PATH=root / "index-manifest.json"):
            (root / "here").mkdir()
            with contextlib.redirect_stdout(io.StringIO()):
                rc = lib.build()
        texts = [json.loads(line)["text"]
                 for line in idx.read_text().splitlines()]
        check("end-to-end: a scratch build indexes the .py "
              "file and the piles, and returns 0",
              rc == 0
              and any("E2EPYTHON" in t for t in texts)
              and any("E2EPILE" in t for t in texts))


if __name__ == "__main__":
    pin_d3()
    pin_d4()
    pin_d5()
    pin_d6a()
    pin_d6b()
    pin_end_to_end_build()
    print(f"librarian2_checks: {C} checks, ALL PASS")
