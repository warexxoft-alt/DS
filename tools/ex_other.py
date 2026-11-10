"""Extract appendix solutions, lab manual, illustrated lecture notes and the course outline."""
import re
import hashlib
from pathlib import Path
import docx
from docx.table import Table
from docx.text.paragraph import Paragraph
from ex_book import blocks, table_rows, clean


def is_consolas(p):
    return any((r.font.name or "").lower() == "consolas" for r in p.runs if r.text.strip())


# =====================================================================================
# Appendix: review answers + practice solutions (chapters 1-3) + classification
# =====================================================================================
def parse_appendix(path):
    d = docx.Document(path)
    out = {"answers": {}, "solutions": {}, "intro": [], "classification": {"undergrad": [], "postgrad": [], "map": [], "rubric": []},
           "recommendations": [], "register": {}}
    chap = None          # 1,2,3
    part = None          # 'ans' | 'sol' | 'other'
    item = None
    tcount = 0
    section = None
    for b in blocks(d):
        if isinstance(b, Table):
            rows = table_rows(b)
            if rows and rows[0][0] == "Topic":
                out["classification"]["map"] = rows
            elif rows and rows[0][0] == "Problem ID":
                for r in rows[1:]:
                    out["register"][r[0]] = {"level": r[2], "hint": r[1]}
            continue
        p = b
        st, tx = p.style.name, p.text.strip()
        if st == "Heading 1":
            m = re.match(r"Appendix ([A-G]) — Chapter (\d+)", tx)
            if m:
                chap = int(m.group(2))
                out["answers"].setdefault(chap, [])
                out["solutions"].setdefault(chap, [])
                section = "chapter"
            else:
                chap = None
                section = tx
            item = None
            continue
        if st == "Heading 2" and chap:
            part = "ans" if "Review questions" in tx else "sol"
            item = None
            continue
        if st == "Heading 2":
            section = tx
            continue
        if st == "Heading 3" and chap:
            if part == "ans":
                m = re.match(r"(\d+)\.\s*(.*)", tx)
                item = {"n": int(m.group(1)), "title": m.group(2), "text": []}
                out["answers"][chap].append(item)
            else:
                m = re.match(r"Exercise (\d+)\s*—\s*(.*)", tx)
                item = {"n": int(m.group(1)), "title": m.group(2), "text": [], "code": "", "analysis": ""}
                out["solutions"][chap].append(item)
            continue
        if not tx:
            continue
        if chap and item is not None:
            if part == "ans":
                item["text"].append(tx)
            else:
                if is_consolas(p) or tx.startswith("#include"):
                    item["code"] = (item["code"] + "\n" + clean(p.text)).strip("\n") if item["code"] else clean(p.text)
                elif tx.startswith("Analysis:"):
                    item["analysis"] = tx[9:].strip()
                else:
                    item["text"].append(tx)
            continue
        # non-chapter sections
        if section == "Editorial note and scope" or section == "How to use this appendix":
            out["intro"].append(tx)
        elif section and section.startswith("D1"):
            out["classification"]["undergrad"].append(tx)
        elif section and section.startswith("D2"):
            out["classification"]["postgrad"].append(tx)
        elif section and section.startswith("D4"):
            out["classification"]["rubric"].append(tx)
        elif section and section.startswith("Appendix E"):
            out["recommendations"].append(tx)
    return out


# =====================================================================================
# Lab manual
# =====================================================================================
def parse_lab(path):
    d = docx.Document(path)
    lab = {"front": {"marking": [], "log": []}, "rules": [], "tools": [], "worked_example": [], "quick": {"commands": [], "debug": [], "safe_pattern": []},
           "labs": [], "mini": {"requirements": [], "milestones": [], "tests": []}, "troubleshoot": [], "checklist": []}
    h1 = None
    h2 = None
    cur = None
    codeacc = []
    tbl_i = 0
    run_label = None

    def flush_code():
        nonlocal codeacc
        if not codeacc:
            return None
        text = "\n".join(codeacc).rstrip()
        codeacc = []
        return text

    def put_code(text):
        if text is None:
            return
        if cur is not None and h2:
            if h2.startswith("Program listing"):
                cur["code"] = text
            elif h2 == "Expected output":
                cur["expected"].append({"label": run_label or "", "text": text})
        elif h1 == "Quick Reference: Commands and Debugging Routine":
            lab["quick"]["safe_pattern"].append(text)
        elif h1 == "Introduction and Laboratory Rules" and h2 and h2.startswith("Before you begin"):
            lab["worked_example"].append({"t": "code", "text": text})

    for b in blocks(d):
        if isinstance(b, Table):
            rows = table_rows(b)
            tbl_i += 1
            head = rows[0][0] if rows else ""
            if len(rows) == 1 and len(rows[0]) == 1:          # call-out box
                text = rows[0][0]
                if cur is not None and text.startswith("Real-life scenario"):
                    cur["scenario"] = text.split(".", 1)[1].strip() if "." in text else text
                elif h1 == "Introduction and Laboratory Rules":
                    lab["worked_example"].append({"t": "note", "text": text})
                elif h1 and h1.startswith("Quick Reference"):
                    lab["quick"]["debug"].append(text)
                elif h1 == "Mini Project: Student Records Manager" and text.startswith("Real-life scenario"):
                    lab["mini"]["scenario"] = text.split(".", 1)[1].strip()
                continue
            if head == "Component":
                lab["front"]["marking"] = rows
            elif head == "Lab":
                lab["front"]["log"] = rows
            elif head == "Task":
                lab["quick"]["commands"] = rows
            elif head == "Chapter link" and cur is not None:
                cur["meta"] = dict(zip(rows[0], rows[1]))
            elif head == "Type" and cur is not None and rows[0][0] == "Type":
                cur["tables"].append({"title": "Reference table", "rows": rows})
            elif head == "Items n" and cur is not None:
                cur["tables"].append({"title": "Comparisons for n items", "rows": rows})
            elif head == "Milestone":
                lab["mini"]["milestones"] = rows
            elif head == "Test":
                lab["mini"]["tests"] = rows
            elif head == "Message (part)":
                lab["troubleshoot"] = rows
            continue
        p = b
        st, tx = p.style.name, p.text.strip()
        if st == "Code":
            codeacc.append(p.text.rstrip("\n"))
            continue
        else:
            put_code(flush_code())
        if st == "Heading 1":
            h1, h2 = tx, None
            m = re.match(r"Laboratory (\d+): (.*)", tx)
            if m:
                cur = {"n": int(m.group(1)), "title": m.group(2), "outcomes": [], "background": [], "procedure": [], "code": "", "expected": [],
                       "questions": [], "tasks": [], "viva": [], "scenario": "", "meta": {}, "tables": []}
                lab["labs"].append(cur)
            else:
                cur = None
            run_label = None
            continue
        if st == "Heading 2":
            h2 = tx
            run_label = None
            continue
        if not tx:
            continue
        if cur is not None:
            if h2 == "Learning outcomes":
                cur["outcomes"].append(tx.lstrip("• ").strip())
            elif h2 == "Background":
                cur["background"].append(tx)
            elif h2 == "Procedure":
                cur["procedure"].append(re.sub(r"^\d+\.\s+", "", tx))
            elif h2 == "Expected output":
                run_label = tx.rstrip(":")
            elif h2 == "Observation questions":
                m = re.match(r"(Q\d+)\.\s+(.*)", tx)
                if m:
                    cur["questions"].append({"id": m.group(1), "text": m.group(2)})
            elif h2 == "Tasks":
                m = re.match(r"Task ([A-Z])\.\s+(.*)", tx)
                if m:
                    cur["tasks"].append({"id": m.group(1), "text": m.group(2), "check": ""})
                elif tx.startswith("Check:") and cur["tasks"]:
                    cur["tasks"][-1]["check"] = tx[6:].strip()
            elif h2 == "Viva questions":
                m = re.match(r"(V\d+)\.\s+(.*)", tx)
                if m:
                    cur["viva"].append({"id": m.group(1), "text": m.group(2)})
            continue
        if h1 == "Introduction and Laboratory Rules":
            if h2 == "How each laboratory is organised":
                lab["rules"].append({"sec": "organisation", "text": tx})
            elif h2 == "Laboratory rules and good practice":
                lab["rules"].append({"sec": "rules", "text": tx.lstrip("• ").strip()})
            elif h2 == "Required tools":
                lab["tools"].append(tx.lstrip("• ").strip())
            elif h2 and h2.startswith("Before you begin"):
                lab["worked_example"].append({"t": "p", "text": tx})
        elif h1 and h1.startswith("Quick Reference"):
            if h2 and h2.startswith("A debugging routine"):
                lab["quick"]["debug"].append(tx)
        elif h1 == "Mini Project: Student Records Manager":
            if h2 == "Requirements":
                lab["mini"]["requirements"].append(re.sub(r"^\d+\.\s+", "", tx))
        elif h1 == "Appendix: Troubleshooting Common Messages":
            if h2 == "Report checklist":
                lab["checklist"].append(tx.lstrip("• ").strip())
    put_code(flush_code())
    return lab


# =====================================================================================
# Illustrated lecture notes
# =====================================================================================
def parse_notes(path, fig_dir):
    fig_dir = Path(fig_dir)
    fig_dir.mkdir(parents=True, exist_ok=True)
    d = docx.Document(path)
    notes = {"title": "", "subtitle": "", "intro": [], "chapters": [], "extras": []}
    ch = sec = sub = None
    pending_img = None
    code_acc = []
    target = None
    seen = {}
    extras_h = None
    part = None            # 'review' | 'answers' within chapter

    def cur_blocks():
        if sub is not None:
            return sub["blocks"]
        if sec is not None:
            return sec["blocks"]
        if ch is not None:
            return ch["blocks"]
        return notes["intro"]

    def flush():
        nonlocal code_acc
        if code_acc:
            cur_blocks().append({"t": "code", "text": "\n".join(code_acc).rstrip()})
            code_acc = []

    for b in blocks(d):
        if isinstance(b, Table):
            flush()
            rows = table_rows(b)
            if extras_h is not None:
                extras_h["blocks"].append({"t": "table", "rows": rows})
            else:
                cur_blocks().append({"t": "table", "rows": rows})
            continue
        p = b
        st, tx = p.style.name, p.text.strip()
        imgs = p._p.xpath('.//a:blip/@r:embed')
        if imgs:
            flush()
            part_ = d.part.related_parts[imgs[0]]
            blob = part_.blob
            h = hashlib.md5(blob).hexdigest()[:8]
            ext = "png" if "png" in part_.content_type else "jpg"
            name = f"fig_{len(seen) + 1:02d}_{h}.{ext}"
            if h not in seen:
                (fig_dir / name).write_bytes(blob)
                seen[h] = name
            pending_img = seen[h]
            continue
        if st == "Caption":
            flush()
            blk = {"t": "fig", "file": pending_img, "caption": tx}
            pending_img = None
            (extras_h["blocks"] if extras_h is not None else cur_blocks()).append(blk)
            continue
        if st == "Title":
            notes["title"] = tx
            continue
        if st == "Subtitle":
            notes["subtitle"] = tx
            continue
        if st == "Heading 1":
            flush()
            m = re.match(r"Chapter (\d+)\s+(.*)", tx)
            if m:
                ch = {"num": int(m.group(1)), "title": m.group(2), "blocks": [], "sections": [], "review": [], "answers": []}
                notes["chapters"].append(ch)
                sec = sub = None
                extras_h = None
            else:
                extras_h = {"title": tx, "blocks": []}
                notes["extras"].append(extras_h)
                ch = sec = sub = None
            part = None
            continue
        if st == "Heading 2" and extras_h is None:
            flush()
            if tx.startswith("Review exercises"):
                part = "review"
                sec = sub = None
                continue
            if tx.startswith("Answer guide"):
                part = "answers"
                sec = sub = None
                continue
            part = None
            m = re.match(r"(\d+\.\d+)\s+(.*)", tx)
            sec = {"id": m.group(1), "title": m.group(2), "blocks": [], "subs": []}
            ch["sections"].append(sec)
            sub = None
            continue
        if st == "Heading 2" and extras_h is not None:
            flush()
            extras_h["blocks"].append({"t": "h", "text": tx})
            continue
        if st == "Heading 3" and extras_h is None:
            flush()
            m = re.match(r"(\d+\.\d+\.\d+)\s+(.*)", tx)
            if m and sec is not None:
                sub = {"id": m.group(1), "title": m.group(2), "blocks": []}
                sec["subs"].append(sub)
            continue
        # body text
        if ch is not None and part in ("review", "answers") and tx:
            m = re.match(r"(\d+)\.\s+(.*)", tx)
            ch["review" if part == "review" else "answers"].append(m.group(2) if m else tx)
            continue
        if is_consolas(p):
            code_acc.append(p.text.rstrip("\n"))
            continue
        flush()
        if not tx:
            continue
        if extras_h is not None:
            extras_h["blocks"].append({"t": "p", "text": tx})
        else:
            cur_blocks().append({"t": "p", "text": tx})
    flush()
    return notes


# =====================================================================================
# Course outline (table of contents document)
# =====================================================================================
def parse_outline(path):
    d = docx.Document(path)
    paras = [(p.style.name, p.text.strip()) for p in d.paragraphs]
    out = {"title": "CPE 661: Data Structures & Algorithms", "meta": "", "chapters": [], "appendices": []}
    for st, tx in paras:
        if "Units" in tx and "Lecture Hours" in tx:
            out["meta"] = tx
    cur = None
    started = False
    pend = None
    for st, tx in paras:
        if not tx:
            continue
        m = re.match(r"Chapter (\d+): (.*)", tx)
        m2 = re.match(r"(\d+\.\d+)\s+(.*)", tx)
        ma = re.match(r"Appendix ([AB]): (.*)", tx)
        if "\t" in tx:
            continue                                   # TOC lines with page numbers
        if m:
            cur = {"num": int(m.group(1)), "title": m.group(2), "sections": []}
            out["chapters"].append(cur)
            pend = None
        elif m2 and cur is not None:
            pend = {"id": m2.group(1), "title": m2.group(2), "desc": ""}
            cur["sections"].append(pend)
        elif ma:
            cur = None
            pend = {"id": ma.group(1), "title": ma.group(2), "desc": []}
            out["appendices"].append(pend)
        elif pend is not None:
            if isinstance(pend["desc"], list):
                pend["desc"].append(tx)
            elif not pend["desc"]:
                pend["desc"] = tx
    # de-duplicate chapters (TOC page repeated headings)
    seen, chapters = set(), []
    for c in out["chapters"]:
        if c["sections"] and c["num"] not in seen:
            seen.add(c["num"])
            chapters.append(c)
    out["chapters"] = chapters
    out["tables"] = [table_rows(t) for t in d.tables]
    return out
