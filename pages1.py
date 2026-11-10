# -*- coding: utf-8 -*-
"""pages1.py - Home, Course Map, Textbook Problems, Review & Practice."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import core
import protect
import ui_style as ui
from core import W, bullets, code_block, done_checkbox, html, is_done, nav_button, para, paras, run_panel, sec


# =====================================================================================
# helpers
# =====================================================================================
def counts_by_chapter():
    content, cat = core.load_content(), core.get_catalog()
    rows = {}
    for c in content["outline"]["chapters"]:
        rows[c["num"]] = dict(Chapter=c["num"], Title=c["title"], Problems=0, Review=0, Notes=0, Labs=0, Projects=0)
    for p in content["problems"]:
        rows.setdefault(p["chapter"], dict(Chapter=p["chapter"], Title="", Problems=0, Review=0, Notes=0, Labs=0, Projects=0))["Problems"] += 1
    for ch, r in content["review"].items():
        rows[int(ch)]["Review"] += len(r["questions"]) + len(r["exercises"])
    for ch in content["notes"]["chapters"]:
        rows[ch["num"]]["Notes"] += len(ch["sections"])
    for L in content["labs"]["labs"]:
        rows[L["chapter"]]["Labs"] += 1
    for p in cat:
        rows[p["chapter"]]["Projects"] += 1
    if 12 in rows:      # chapter 12 (labs & programming assignments) is realised by the laboratory workbook
        rows[12]["Labs"] = len(content["labs"]["labs"]) + 1
    return [rows[k] for k in sorted(rows)]


def fig_count(content):
    files = set()

    def walk(blocks):
        for b in blocks:
            if b["t"] == "fig" and b.get("file"):
                files.add(b["file"])

    for ch in content["notes"]["chapters"]:
        walk(ch["blocks"])
        for s in ch["sections"]:
            walk(s["blocks"])
            for u in s["subs"]:
                walk(u["blocks"])
    return len(files)


# =====================================================================================
# HOME
# =====================================================================================
def page_home():
    content, cat = core.load_content(), core.get_catalog()
    n_prob = len(content["problems"])
    n_rev = sum(len(r["questions"]) for r in content["review"].values())
    n_pra = sum(len(r["exercises"]) for r in content["review"].values())
    n_lab = len(content["labs"]["labs"])
    n_fig = fig_count(content)
    n_src = len(core.all_sources(content, cat))

    html(ui.hero(core.LOGO_B64, "Data Structures & Algorithms with C++",
                 "Practical Studio · problems, solutions, labs and real-life projects — all runnable in your browser",
                 ["Rivers State University", "CPE 661", "C++17", f"{n_src} runnable programs"]))

    tiles = [(n_prob, "Textbook problems", "Chapters 1, 2, 3, 5, 7, 8, 9, 11"),
             (f"{n_rev + n_pra}", "Review & practice", f"{n_rev} questions · {n_pra} coded solutions"),
             (f"{n_lab}+1", "Laboratories", "10 labs + Student Records mini project"),
             (len(cat), "Real-life projects", "20 families × 10 variants"),
             (n_fig, "Illustrated figures", "Lecture notes, chapters 1–5"),
             (len(content["outline"]["chapters"]), "Course chapters", "CPE 661 outline, mapped to every resource")]
    for r in range(2):
        cols = st.columns(3)
        for c, t in zip(cols, tiles[r * 3:(r + 1) * 3]):
            c.markdown(ui.tile(*t), unsafe_allow_html=True)
        st.write("")

    sec("Choose your path")
    a, b, c, d = st.columns(4)
    with a:
        html('<div class="card"><h4>📖 Learn</h4><span class="muted">Illustrated lecture notes, concept notes and C++ tutorial notes for every chapter.</span></div>')
        nav_button("Open lecture notes", core.PAGE_NOTES, "h_notes")
    with b:
        html('<div class="card"><h4>🧠 Practise</h4><span class="muted">129 solved textbook problems plus review questions and practice exercises.</span></div>')
        nav_button("Open textbook problems", core.PAGE_BOOK, "h_book")
    with c:
        html('<div class="card"><h4>🔬 Build</h4><span class="muted">Guided laboratories, a mini project and 200 real-life C++ programs.</span></div>')
        nav_button("Open the laboratory", core.PAGE_LAB, "h_lab")
    with d:
        html('<div class="card"><h4>✅ Check</h4><span class="muted">Compile every program in one click and export all source code.</span></div>')
        nav_button("Verify & export", core.PAGE_VERIFY, "h_ver")

    left, right = st.columns([1, 1])
    with left:
        sec("Your progress (this session)")
        done = core.done_set()
        groups = [("Textbook problems", "P:", n_prob), ("Review & practice", "R:", n_rev + n_pra), ("Laboratories", "L:", n_lab),
                  ("Real-life projects", "J:", len(cat))]
        for label, prefix, total in groups:
            k = sum(1 for d in done if d.startswith(prefix))
            st.progress(min(1.0, k / total) if total else 0.0, text=f"{label}: {k} / {total}")
        st.caption("Tick “Mark as completed” on any item. Use the sidebar’s **Progress** box to save or restore your progress file.")
    with right:
        sec("Resources per course chapter")
        df = pd.DataFrame(counts_by_chapter()).set_index("Chapter")
        st.bar_chart(df[["Problems", "Review", "Notes", "Labs", "Projects"]], height=260,
                     color=["#0F7A36", "#D9A521", "#25306B", "#17A2B8", "#8E6BBF"])

    with st.expander("🚀 How to use this studio"):
        bullets([
            "Pick a section in the sidebar. Use the **search box** to find any problem, concept, lab or project.",
            "Every program has a **▶ Compile & run** button. Book problems are compared against the output printed in the textbook.",
            "Open **Compiler settings** in the sidebar to change the C++ standard, enable sanitizers, or run online with Wandbox.",
            "In the **Laboratory**, answer the observation questions, fill the results table and download your lab report.",
            "Use **Verify & Export** to prove that your compiler setup builds all programs, and to download every source file.",
        ])


# =====================================================================================
# COURSE MAP
# =====================================================================================
def page_map():
    content = core.load_content()
    outline = content["outline"]
    html(ui.hero(core.LOGO_B64, "Course Map", outline.get("meta") or "CPE 661 · Data Structures and Algorithms",
                 ["12 chapters", "Linked to every resource"], slim=True))
    rows = counts_by_chapter()
    df = pd.DataFrame(rows)
    st.dataframe(df, hide_index=True, **W, height=35 * (len(df) + 1) + 3,
                 column_config={"Chapter": st.column_config.NumberColumn(width="small"),
                                "Problems": st.column_config.ProgressColumn("Textbook problems", min_value=0, max_value=30, format="%d"),
                                "Projects": st.column_config.ProgressColumn("Projects", min_value=0, max_value=30, format="%d")})
    gaps = [r["Chapter"] for r in rows if r["Problems"] == 0 and r["Chapter"] != 12]
    if gaps:
        st.info(f"The supplied textbook manuscript has no problem sets for chapters {', '.join(map(str, gaps))}. "
                "Those topics are still covered here by the lecture notes (chapter 4) and the 200 real-life projects "
                "(queues, stacks and priority queues for chapter 6; sorting for chapter 10). Chapter 12 is realised by the Laboratory workbook.")

    sec("Chapter details")
    by_ch = {r["Chapter"]: r for r in rows}
    for c in outline["chapters"]:
        r = by_ch[c["num"]]
        with st.expander(f"Chapter {c['num']}: {c['title']}   ·   {r['Problems']} problems · {r['Notes']} note sections · {r['Labs']} labs · {r['Projects']} projects"):
            for s in c["sections"]:
                st.markdown(f"**{s['id']} {core.esc_md(s['title'])}**")
                if s["desc"]:
                    st.caption(s["desc"])
            b1, b2, b3, b4 = st.columns(4)
            with b1:
                if r["Problems"]:
                    nav_button(f"Problems ({r['Problems']})", core.PAGE_BOOK, f"m_b{c['num']}", book_mode="Problems", book_ch=c["num"],
                               book_secf="All", book_lvl=[], book_q="", book_hide=False)
            with b2:
                if r["Notes"]:
                    nav_button(f"Lecture notes ({r['Notes']})", core.PAGE_NOTES, f"m_n{c['num']}", note_ch=c["num"])
            with b3:
                if r["Labs"]:
                    lab = next((L for L in content["labs"]["labs"] if L["chapter"] == c["num"]), None)
                    nav_button("Laboratory", core.PAGE_LAB, f"m_l{c['num']}", lab_sel=f"Lab {lab['n']}" if lab else "Handbook")
            with b4:
                if r["Projects"]:
                    nav_button(f"Projects ({r['Projects']})", core.PAGE_PROJ, f"m_j{c['num']}", proj_ch=c["num"], proj_q="", proj_cat=[], proj_lvl=[])
    if outline.get("appendices"):
        sec("Appendices in the outline")
        for a in outline["appendices"]:
            desc = " ".join(a["desc"]) if isinstance(a["desc"], list) else a["desc"]
            st.markdown(f"**Appendix {a['id']}: {core.esc_md(a['title'])}**")
            if desc:
                st.caption(desc)


# =====================================================================================
# TEXTBOOK PROBLEMS
# =====================================================================================
def _problem_view(p, content):
    prog = core.problem_programs(p)
    key = f"P:{p['id']}"
    chip_html = (ui.chip(f"Chapter {p['chapter']}", "green") + ui.chip(f"Section {p['section']} · {p['section_title']}", "gray")
                 + ui.level_chip(p["level"]) + (ui.chip("✔ completed", "done") if is_done(key) else ""))
    html(f"<h3 style='margin:4px 0'>Problem {p['id']} · {core.esc_md(p['title'])}</h3>{chip_html}")
    t1, t2, t3 = st.tabs(["📋 Problem & solution", "💻 Code & output", "▶ Run & check"])
    with t1:
        sec("Problem")
        st.markdown(f'<div class="problem">{ui.esc(p["statement"]).replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
        if p["solution"]:
            sec("Solution approach")
            paras(p["solution"])
        if p["analysis"]:
            sec("Analysis")
            st.markdown(f'<div class="answer">{"<br><br>".join(ui.esc(a) for a in p["analysis"])}</div>', unsafe_allow_html=True)
        if p["level_full"]:
            st.caption(f"Classification: {p['level_full']}")
    with t2:
        n_code = 0
        for b in p["blocks"]:
            label = core.BLOCK_LABELS.get(b["kind"], b["kind"])
            if b["kind"] == "code":
                n_code += 1
                label = f"💻 Program {n_code}" if len(prog) > 1 else "💻 Program"
            st.markdown(f"**{label}**")
            code_block(b["text"], {"code": "cpp", "shell": "bash"}.get(b["kind"], "text"))
        protect.dl("⬇ Download program(s) as .cpp", "\n\n// ---------------- next program ----------------\n\n".join(x["code"] for x in prog),
                           file_name=f"problem_{p['id'].replace('.', '_')}.cpp", key=f"dl_p_{p['id']}")
    with t3:
        if not prog:
            st.info("This problem has no program listing.")
        else:
            if len(prog) > 1:
                pick = st.radio("Which program?", range(len(prog)), format_func=lambda i: prog[i]["label"], horizontal=True, key=f"pp_{p['id']}")
            else:
                pick = 0
            pr = prog[pick]
            run_panel(f"book_{p['id']}_{pick}", pr["code"], expected=pr["expected"], expect_fail=pr["expect_fail"])
    st.write("")
    done_checkbox(key)


def _book_problems(content):
    problems = content["problems"]
    chapters = sorted({p["chapter"] for p in problems})
    ch_titles = {c["num"]: c["title"] for c in content["chapters"]}
    f1, f2, f3, f4 = st.columns([1.3, 1.3, 1.2, 1.6])
    ch = f1.selectbox("Chapter", ["All"] + chapters, key="book_ch", format_func=lambda c: c if c == "All" else f"{c} · {ch_titles[c][:28]}")
    secs = sorted({p["section"] for p in problems if ch == "All" or p["chapter"] == ch})
    if st.session_state.get("book_secf", "All") not in ["All"] + secs:
        st.session_state["book_secf"] = "All"
    sc = f2.selectbox("Section", ["All"] + secs, key="book_secf")
    lv = f3.multiselect("Level", ["UG Core", "Adv UG + PG ext", "UG + PG ext"], key="book_lvl")
    q = f4.text_input("Search", key="book_q", placeholder="stack, tax, temperature …").lower().strip()
    hide = st.checkbox("Hide completed problems", key="book_hide")

    shown = [p for p in problems
             if (ch == "All" or p["chapter"] == ch) and (sc == "All" or p["section"] == sc) and (not lv or p["level"] in lv)
             and (not q or all(w in (p["title"] + " " + p["statement"] + " " + p["section_title"] + " " + p["id"]).lower() for w in q.split()))
             and not (hide and is_done(f"P:{p['id']}"))]
    if not shown:
        st.warning("No problems match these filters.")
        return
    ids = [p["id"] for p in shown]
    if st.session_state.get("book_sel") not in ids:
        st.session_state["book_sel"] = ids[0]
    by_id = {p["id"]: p for p in problems}

    def step(d):
        cur = ids.index(st.session_state["book_sel"])
        st.session_state["book_sel"] = ids[(cur + d) % len(ids)]

    n1, n2, n3 = st.columns([1, 6, 1])
    n1.button("◀ Prev", on_click=step, args=(-1,), key="book_prev", **W)
    n2.selectbox("Problem", ids, key="book_sel", label_visibility="collapsed",
                 format_func=lambda i: f"{i} · {by_id[i]['title']}")
    n3.button("Next ▶", on_click=step, args=(1,), key="book_next", **W)
    _problem_view(by_id[st.session_state["book_sel"]], content)


def _concepts(content):
    chs = {c["num"]: c for c in content["chapters"]}
    c1, c2 = st.columns(2)
    num = c1.selectbox("Chapter", list(chs), key="con_ch", format_func=lambda n: f"{n} · {chs[n]['title']}")
    secs = chs[num]["sections"]
    sec_ids = [s["id"] for s in secs]
    if st.session_state.get("con_sec") not in sec_ids:
        st.session_state["con_sec"] = sec_ids[0]
    sid = c2.selectbox("Section", sec_ids, key="con_sec", format_func=lambda i: f"{i} · {next(s['title'] for s in secs if s['id'] == i)}")
    s = next(x for x in secs if x["id"] == sid)
    if chs[num]["intro"]:
        with st.expander("Chapter introduction"):
            paras(chs[num]["intro"])
    html(f"<h3 style='margin:6px 0'>{sid} · {core.esc_md(s['title'])}</h3>")
    sec("Concept notes")
    run_i = 0
    for b in s["concept"]:
        if b["t"] == "p":
            (bullets([b["text"]]) if b.get("list") else para(b["text"]))
        elif b["t"] == "table":
            core.show_table(b["rows"], b.get("caption"))
        elif b["t"] in ("code", "output"):
            code_block(b["text"], "cpp" if b["t"] == "code" else "text")
    if s["tutorials"]:
        sec("C++ tutorial notes")
        for ti, t in enumerate(s["tutorials"]):
            with st.expander(f"🛠 {t['title'] or 'Tutorial note'}", expanded=False):
                items = t["items"]
                for i, it in enumerate(items):
                    if it["t"] == "p":
                        para(it["text"])
                    elif it["t"] == "code":
                        code_block(it["text"], "cpp")
                        if "int main" in it["text"]:
                            exp = items[i + 1]["text"] if i + 1 < len(items) and items[i + 1]["t"] == "output" else None
                            run_panel(f"tut_{sid}_{ti}_{i}", it["text"], expected=exp)
                    elif it["t"] == "output":
                        st.caption("Output printed in the book")
                        code_block(it["text"], "text")
    st.write("")
    prob_n = sum(1 for p in content["problems"] if p["section"] == sid)
    if prob_n:
        nav_button(f"▶ Practise: the {prob_n} problems in section {sid}", core.PAGE_BOOK, f"con_go_{sid}", book_mode="Problems",
                   book_ch=num, book_secf=sid, book_lvl=[], book_q="", book_hide=False)


def page_book():
    content = core.load_content()
    html(ui.hero(core.LOGO_B64, "Textbook Problems & Solutions",
                 "129 worked problems with full solutions, programs, printed output and analysis", ["Problems", "Concepts", "C++ tutorial notes"], slim=True))
    mode = st.radio("View", ["Problems", "Concepts & tutorials"], horizontal=True, key="book_mode", label_visibility="collapsed")
    if mode == "Problems":
        _book_problems(content)
    else:
        _concepts(content)


# =====================================================================================
# REVIEW & PRACTICE
# =====================================================================================
def _attempt_reveal(key, label_attempt="Write your own answer first (optional)"):
    st.text_area(label_attempt, key=f"att_{key}", height=90)
    return st.toggle("Show the model answer", key=f"tog_{key}")


def _textbook_review(content):
    nums = sorted(int(k) for k in content["review"])
    chn = {c["num"]: c["title"] for c in content["chapters"]}
    ch = st.radio("Chapter", nums, horizontal=True, key="rev_ch", format_func=lambda n: f"Chapter {n}")
    r = content["review"][str(ch)]
    st.markdown(f"#### {core.esc_md(chn[ch])}")
    t1, t2, t3 = st.tabs([f"📌 Summary ({len(r['summary'])})", f"❓ Review questions ({len(r['questions'])})", f"🧑‍💻 Practice exercises ({len(r['exercises'])})"])
    with t1:
        bullets(r["summary"])
    with t2:
        for i, q in enumerate(r["questions"], 1):
            k = f"R:{ch}:q{i}"
            with st.expander(f"Q{i}. {q['q']}", expanded=False):
                if _attempt_reveal(f"{ch}_q{i}"):
                    if q["title"]:
                        st.markdown(f"**{core.esc_md(q['title'])}**")
                    st.markdown(f'<div class="answer">{ui.esc(q["answer"])}</div>', unsafe_allow_html=True)
                done_checkbox(k, "✔ I can answer this")
    with t3:
        for i, e in enumerate(r["exercises"], 1):
            k = f"R:{ch}:e{i}"
            with st.expander(f"Exercise {i}. {e['title'] or ''}".strip(), expanded=False):
                st.markdown(f'<div class="problem">{ui.esc(e["text"])}</div>', unsafe_allow_html=True)
                if _attempt_reveal(f"{ch}_e{i}", "Sketch your plan / code first (optional)"):
                    if e["explanation"]:
                        para(e["explanation"])
                    code_block(e["code"], "cpp")
                    if e["analysis"]:
                        st.markdown(f'<div class="answer"><b>Analysis.</b> {ui.esc(e["analysis"])}</div>', unsafe_allow_html=True)
                    if e["runnable"]:
                        st.markdown("**Run it**")
                        if e["runnable"] != e["code"]:
                            st.caption("The book lists this solution as fragments / several files; the runnable version below is "
                                       "a single-file build with a small `main` added.")
                            code_block(e["runnable"], "cpp")
                        run_panel(f"rev_{ch}_{i}", e["runnable"], show_stdin=False)
                done_checkbox(k, "✔ Completed")


def _notes_review(content):
    chs = [c for c in content["notes"]["chapters"] if c["review"]]
    ch = st.radio("Lecture-note chapter", [c["num"] for c in chs], horizontal=True, key="rev_nch", format_func=lambda n: f"Chapter {n}")
    c = next(x for x in chs if x["num"] == ch)
    st.markdown(f"#### {core.esc_md(c['title'])}")
    st.caption("Exercises from the illustrated lecture notes, with the lecturer’s answer guide.")
    for i, q in enumerate(c["review"], 1):
        with st.expander(f"Exercise {i}. {q[:110]}{'…' if len(q) > 110 else ''}"):
            para(q)
            if _attempt_reveal(f"n{ch}_{i}"):
                if i - 1 < len(c["answers"]):
                    st.markdown(f'<div class="answer">{ui.esc(c["answers"][i - 1])}</div>', unsafe_allow_html=True)
            done_checkbox(f"R:n{ch}:{i}", "✔ Completed")


def page_review():
    content = core.load_content()
    html(ui.hero(core.LOGO_B64, "Review & Practice", "Chapter summaries, review questions with model answers, and practice exercises with runnable solutions",
                 ["Appendix solutions", "Lecture-note exercises"], slim=True))
    src = st.radio("Source", ["Textbook chapters 1–3 (with appendix solutions)", "Lecture-note exercises (chapters 1–5)"],
                   horizontal=True, key="rev_src", label_visibility="collapsed")
    if src.startswith("Textbook"):
        _textbook_review(content)
    else:
        _notes_review(content)
