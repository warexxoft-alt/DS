"""Extract the main textbook (problems, solutions, code, outputs, tutorial notes, reviews)."""
import re
import docx
from docx.table import Table
from docx.text.paragraph import Paragraph


def blocks(doc):
    for ch in doc.element.body.iterchildren():
        if ch.tag.endswith('}p'):
            yield Paragraph(ch, doc)
        elif ch.tag.endswith('}tbl'):
            yield Table(ch, doc)


def table_rows(t):
    return [[c.text.strip().replace("\n", " ") for c in r.cells] for r in t.rows]


SRC_RE = re.compile(r"#include|int main\s*\(|^\s*(struct|class|template\s*<|namespace|using namespace|enum class|union)\b|^\s*(int|void|double|bool|char|long|auto|std::\w+)\s+\w+[^\n]*[;{]\s*$", re.M)


def is_source(text):
    return bool(SRC_RE.search(text))


def kind_of(text):
    if text.lstrip().startswith("$ "):
        return "shell"
    return "code" if is_source(text) else "output"


def clean(t):
    return re.sub(r"[ \t]+\n", "\n", t).strip("\n")


def parse_book(path):
    d = docx.Document(path)
    started = False
    chapters, ch, sec = [], None, None
    prob, tut, mode = None, None, None
    rev_part = None
    pending_caption = None

    def new_section(num, title):
        nonlocal sec
        sec = {"id": num, "title": title, "concept": [], "tables": [], "tutorials": [], "problems": []}
        ch["sections"].append(sec)

    for b in blocks(d):
        if isinstance(b, Table):
            if started and sec is not None and mode == "concept":
                sec["concept"].append({"t": "table", "caption": pending_caption or "", "rows": table_rows(b)})
                pending_caption = None
            continue
        p = b
        st, tx = p.style.name, p.text.strip()
        if not started:
            if st == "Heading 1":
                started = True
            continue
        if st == "Heading 2":
            m = re.match(r"Chapter (\d+):\s*(.*)", tx)
            if m:
                ch = {"num": int(m.group(1)), "title": m.group(2), "intro": [], "sections": [], "review": None}
                chapters.append(ch)
                sec = prob = tut = None
                mode = "intro"
            else:
                sec = prob = tut = None
                mode = None
            continue
        if st == "Heading 3":
            prob = tut = None
            m = re.match(r"(\d+\.\d+)\s+(.*)", tx)
            if m and ch:
                new_section(m.group(1), m.group(2))
                mode = "section"
            elif re.match(r"Chapter \d+ Review", tx) and ch:
                ch["review"] = {"summary": [], "questions": [], "exercises": []}
                mode = "review"
                rev_part = None
            else:
                mode = None
            continue
        if st == "Heading 4":
            m = re.match(r"Problem (\d+\.\d+\.\d+)", tx)
            if m and sec is not None:
                prob = {"id": m.group(1), "tag": "", "statement": "", "solution": [], "code": [], "analysis": [], "stage": "stmt",
                        "chapter": ch["num"], "section": sec["id"]}
                sec["problems"].append(prob)
                mode = "problem"
                tut = None
            continue
        if st.startswith("toc") or st in ("index 1", "index heading", "table of figures"):
            continue
        if st == "Caption":
            pending_caption = tx
            continue

        if st == "Normal" and tx == "Chapter Review" and ch is not None:
            if ch["review"] is None:
                ch["review"] = {"summary": [], "questions": [], "exercises": []}
            prob = tut = None
            mode = "review"
            rev_part = None
            continue

        # ---- review section --------------------------------------------------------------
        if mode == "review" and ch and ch["review"] is not None:
            rv = ch["review"]
            if st == "Normal":
                if tx == "Summary":
                    rev_part = "summary"
                elif tx == "Review questions":
                    rev_part = "questions"
                elif tx == "Practice exercises":
                    rev_part = "exercises"
                continue
            if st == "List Paragraph" and rev_part:
                rv[rev_part].append(tx)
                continue
            continue

        if st == "Normal" and tx == "Concept" and sec is not None:
            mode = "concept"
            prob = tut = None
            continue

        # ---- problem start (Normal style format) -----------------------------------------
        m = re.match(r"Problem (\d+\.\d+\.\d+) \(([^)]*)\)\.\s*(.*)", tx, re.S)
        if st == "Normal" and m and sec is not None:
            prob = {"id": m.group(1), "tag": m.group(2), "statement": m.group(3).strip(), "solution": [], "code": [], "analysis": [],
                    "stage": "stmt", "chapter": ch["num"], "section": sec["id"]}
            sec["problems"].append(prob)
            mode = "problem"
            tut = None
            continue

        # ---- inside a problem -------------------------------------------------------------
        if mode == "problem" and prob is not None:
            if st == "Code":
                prob["code"].append({"kind": kind_of(tx), "text": clean(p.text)})
                continue
            if not tx:
                continue
            if tx.startswith("Problem.") and prob["stage"] == "stmt" and not prob["statement"]:
                prob["statement"] = tx[len("Problem."):].strip()
                continue
            if tx == "Solution" or tx.startswith("Solution."):
                prob["stage"] = "sol"
                if tx.startswith("Solution."):
                    prob["solution"].append(tx[len("Solution."):].strip())
                continue
            if tx.startswith("Analysis:") or tx.startswith("Analysis."):
                prob["stage"] = "ana"
                prob["analysis"].append(tx[9:].strip())
                continue
            if prob["stage"] == "stmt":
                prob["statement"] += "\n\n" + tx
            elif prob["stage"] == "sol":
                prob["solution"].append(tx)
            else:
                prob["analysis"].append(tx)
            continue

        # ---- concept / tutorial text --------------------------------------------------------
        if st == "Normal" and sec is not None:
            if tx.startswith("C++ Tutorial Note"):
                title = tx.split(":", 1)[1].strip() if ":" in tx else ""
                tut = {"title": title, "items": []}
                sec["tutorials"].append(tut)
                mode = "tutorial"
                continue
            if mode == "tutorial" and tut is not None and tut["title"] == "" and tx:
                tut["title"] = tx
                continue

        if mode == "tutorial" and tut is not None:
            if st == "Code":
                tut["items"].append({"t": kind_of(tx), "text": clean(p.text)})
            elif tx:
                tut["items"].append({"t": "p", "text": tx})
            continue
        if mode == "concept" and sec is not None:
            if st == "Code":
                sec["concept"].append({"t": kind_of(tx), "text": clean(p.text)})
            elif tx:
                sec["concept"].append({"t": "p", "text": tx, "list": st == "List Paragraph"})
            continue
        if mode == "intro" and ch is not None and tx and st in ("Normal", "List Paragraph"):
            ch["intro"].append(tx)
            continue
    return chapters


def post(chapters):
    for c in chapters:
        for s in c["sections"]:
            for p in s["problems"]:
                kinds = [b["kind"] for b in p["code"]]
                for i, b in enumerate(p["code"]):
                    if b["kind"] == "output" and "code" in kinds[i + 1:]:
                        b["kind"] = "diagram"
    return chapters
