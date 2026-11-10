# -*- coding: utf-8 -*-
"""pages2.py - Lecture Notes, Laboratory, 200 Real-life Projects."""
from __future__ import annotations

import random
import re

import pandas as pd
import streamlit as st

import core
import protect
import ui_style as ui
from core import W, bullets, code_block, done_checkbox, html, is_done, nav_button, numbered, para, paras, run_panel, sec, show_table


# =====================================================================================
# LECTURE NOTES
# =====================================================================================
def render_blocks(blocks, key):
    for i, b in enumerate(blocks):
        t = b["t"]
        if t == "p":
            para(b["text"])
        elif t == "h":
            st.markdown(f"**{core.esc_md(b['text'])}**")
        elif t == "fig":
            path = core.figure_path(b["file"]) if b.get("file") else None
            if path and path.exists():
                st.image(str(path), caption=b["caption"], **W)
            else:
                st.caption(b["caption"])
        elif t == "code":
            lang = core.lang_of(b["text"])
            code_block(b["text"], lang)
            if lang == "cpp" and "int main" in b["text"]:
                if st.toggle("▶ Run this example", key=f"nt_{key}_{i}"):
                    run_panel(f"note_{key}_{i}", b["text"], show_stdin=False)
        elif t == "table":
            show_table(b["rows"])


def all_figures(notes):
    out, seen = [], set()

    def walk(blocks, ch, where):
        for b in blocks:
            if b["t"] == "fig" and b.get("file") and b["file"] not in seen:
                seen.add(b["file"])
                out.append((ch, where, b["file"], b["caption"]))

    for c in notes["chapters"]:
        walk(c["blocks"], c["num"], c["title"])
        for s in c["sections"]:
            walk(s["blocks"], c["num"], s["title"])
            for u in s["subs"]:
                walk(u["blocks"], c["num"], u["title"])
    return out


def page_notes():
    content = core.load_content()
    notes = content["notes"]
    html(ui.hero(core.LOGO_B64, "Illustrated Lecture Notes", notes.get("subtitle") or "Chapters 1–5 with figures, worked code and review exercises",
                 ["5 chapters", f"{len(all_figures(notes))} figures"], slim=True))
    t1, t2, t3 = st.tabs(["📚 Chapters", "🖼 Figure gallery", "📎 Course resources"])
    with t1:
        nums = [c["num"] for c in notes["chapters"]]
        titles = {c["num"]: c["title"] for c in notes["chapters"]}
        num = st.radio("Chapter", nums, horizontal=True, key="note_ch", format_func=lambda n: f"Ch {n}", label_visibility="collapsed")
        ch = next(c for c in notes["chapters"] if c["num"] == num)
        st.markdown(f"### Chapter {num} · {core.esc_md(titles[num])}")
        if ch["blocks"]:
            render_blocks(ch["blocks"], f"{num}_intro")
        for si, s in enumerate(ch["sections"]):
            with st.expander(f"{s['id']}  {s['title']}", expanded=(si == 0)):
                render_blocks(s["blocks"], f"{s['id']}")
                for u in s["subs"]:
                    st.markdown(f"#### {u['id']} {core.esc_md(u['title'])}")
                    render_blocks(u["blocks"], f"{u['id']}")
        if ch["review"]:
            st.write("")
            nav_button(f"▶ Practise the {len(ch['review'])} review exercises for chapter {num}", core.PAGE_REVIEW, f"nt_rev_{num}",
                       rev_src="Lecture-note exercises (chapters 1–5)", rev_nch=num)
    with t2:
        figs = all_figures(notes)
        chs = sorted({f[0] for f in figs})
        pick = st.multiselect("Filter by chapter", chs, default=chs, key="fig_ch")
        sel = [f for f in figs if f[0] in pick]
        for row in range(0, len(sel), 3):
            cols = st.columns(3)
            for col, (ch, where, file, cap) in zip(cols, sel[row:row + 3]):
                p = core.figure_path(file)
                if p.exists():
                    col.image(str(p), caption=cap, **W)
    with t3:
        for e in notes["extras"]:
            with st.expander(e["title"]):
                render_blocks(e["blocks"], re.sub(r"\W+", "", e["title"])[:12])


# =====================================================================================
# LABORATORY
# =====================================================================================
def _lab_handbook(lab):
    t = st.tabs(["📖 How labs work", "🧰 Tools & worked example", "⚡ Quick reference", "🩺 Troubleshooting", "🎯 Marking & log", "👤 My details"])
    with t[0]:
        sec("How each laboratory is organised")
        for r in (x for x in lab["rules"] if x["sec"] == "organisation"):
            lead, _, rest = r["text"].partition(". ")
            st.markdown(f"**{core.esc_md(lead.lstrip('• ').strip())}.** {core.esc_md(rest)}" if rest else core.esc_md(r["text"]))
        sec("Laboratory rules and good practice")
        bullets([r["text"] for r in lab["rules"] if r["sec"] == "rules"])
    with t[1]:
        sec("Required tools")
        bullets(lab["tools"])
        sec("Worked example: compile and run")
        for it in lab["worked_example"]:
            if it["t"] == "p":
                para(it["text"])
            elif it["t"] == "code":
                code_block(it["text"], "cpp")
            else:
                st.info(it["text"])
    with t[2]:
        sec("Commands")
        show_table(lab["quick"]["commands"])
        sec("A debugging routine")
        paras(lab["quick"]["debug"])
        if lab["quick"]["safe_pattern"]:
            sec("Safe way to read a number")
            for c in lab["quick"]["safe_pattern"]:
                code_block(c, "cpp")
    with t[3]:
        show_table(lab["troubleshoot"])
        sec("Report checklist")
        bullets(lab["checklist"])
    with t[4]:
        sec("Marking scheme")
        show_table(lab["front"]["marking"])
        sec("Lab log (instructor sign-off)")
        show_table(lab["front"]["log"])
    with t[5]:
        st.caption("These details are printed on your downloadable lab reports. They stay in this browser session only.")
        a, b = st.columns(2)
        a.text_input("Full name", key="stu_name")
        b.text_input("Matric number", key="stu_matric")
        c, d = st.columns(2)
        c.text_input("Level / programme", key="stu_level")
        d.text_input("Session", key="stu_session")


def _stu_header():
    g = lambda k: st.session_state.get(k, "") or "—"
    return (f"**Name:** {g('stu_name')}  \n**Matric number:** {g('stu_matric')}  \n"
            f"**Level / programme:** {g('stu_level')}  \n**Session:** {g('stu_session')}")


def _lab_report(L):
    n = L["n"]
    lines = [f"# Laboratory {n}: {L['title']}", "", _stu_header(), "", "## Aim / learning outcomes", ""]
    lines += [f"- {o}" for o in L["outcomes"]]
    lines += ["", "## Program", "", "```cpp", L["code"], "```", ""]
    out = st.session_state.get(f"lab_out_{n}")
    if out:
        lines += ["## Output of my run", "", "```text", out, "```", ""]
    lines += ["## Observations", ""]
    for q in L["questions"]:
        lines += [f"**{q['id']}. {q['text']}**", "", st.session_state.get(f"lab{n}_{q['id']}", "") or "_(not answered)_", ""]
    lines += ["## Tasks", ""]
    for tk in L["tasks"]:
        lines += [f"**Task {tk['id']}.** {tk['text']}", "", f"_Check:_ {tk['check']}", "", st.session_state.get(f"lab{n}_task{tk['id']}", "") or "_(no notes)_", ""]
    df = st.session_state.get(f"lab_tbl_{n}")
    if isinstance(df, pd.DataFrame) and df.replace("", pd.NA).dropna(how="all").shape[0]:
        lines += ["## Results table", "", df.to_markdown(index=False) if hasattr(df, "to_markdown") and _has_tabulate() else df.to_csv(index=False), ""]
    lines += ["## Viva preparation", ""]
    for v in L["viva"]:
        lines += [f"**{v['id']}. {v['text']}**", "", st.session_state.get(f"lab{n}_{v['id']}", "") or "_(not answered)_", ""]
    return "\n".join(lines)


def _has_tabulate():
    try:
        import tabulate  # noqa: F401
        return True
    except Exception:
        return False


def _lab_view(L):
    n = L["n"]
    meta = "".join(ui.chip(f"{k}: {v}", "gray") for k, v in L["meta"].items())
    html(f"<h3 style='margin:4px 0'>Laboratory {n} · {core.esc_md(L['title'])}</h3>{meta}"
         + (ui.chip("✔ completed", "done") if is_done(f"L:{n}") else ""))
    tabs = st.tabs(["🎯 Aim & background", "🛠 Procedure", "💻 Program & run", "❓ Observations", "✍ Tasks", "🗣 Viva", "📄 Report"])
    with tabs[0]:
        if L["scenario"]:
            st.markdown(f'<div class="scenario"><b>Real-life scenario.</b> {ui.esc(L["scenario"])}</div>', unsafe_allow_html=True)
        sec("Learning outcomes")
        bullets(L["outcomes"])
        sec("Background")
        paras(L["background"])
        for t in L["tables"]:
            sec(t["title"])
            show_table(t["rows"])
    with tabs[1]:
        sec("Procedure")
        numbered(L["procedure"])
    with tabs[2]:
        code_block(L["code"], "cpp")
        protect.dl("⬇ Download program", L["code"], file_name=L["meta"].get("Program file", f"lab{n}.cpp") if isinstance(L["meta"].get("Program file"), str) else f"lab{n}.cpp",
                           key=f"dl_lab_{n}")
        runs = L["expected"] or [{"label": "", "text": "", "stdin": ""}]
        idx = 0
        if len(runs) > 1:
            idx = st.radio("Run scenario", range(len(runs)), horizontal=True, key=f"labrun_{n}",
                           format_func=lambda i: runs[i]["label"] or f"Run {i + 1}")
        sec("Compile & run")
        run = runs[idx]
        res = run_panel(f"lab_{n}_{idx}", L["code"], stdin=run.get("stdin", ""), expected=run.get("text") or None,
                        show_stdin=True)
        if res and res["stdout"]:
            st.session_state[f"lab_out_{n}"] = res["stdout"]
        if run.get("text"):
            with st.container():
                st.caption(f"Expected output recorded in the manual — {run['label'] or 'reference run'}")
                st.code(run["text"], language="text")
    with tabs[3]:
        st.caption("Write your observation for each question. Your answers are used in the report tab.")
        for q in L["questions"]:
            st.text_area(f"{q['id']}. {q['text']}", key=f"lab{n}_{q['id']}", height=80)
    with tabs[4]:
        for tk in L["tasks"]:
            html(f"<div class='card'><b>Task {tk['id']}.</b> {ui.esc(tk['text'])}"
                 f"<br><span class='muted'>✔ Check: {ui.esc(tk['check'])}</span></div>")
            st.text_area(f"My notes / result for task {tk['id']}", key=f"lab{n}_task{tk['id']}", height=70)
            done_checkbox(f"L:{n}:task{tk['id']}", f"✔ Task {tk['id']} done")
    with tabs[5]:
        for v in L["viva"]:
            with st.expander(f"{v['id']}. {v['text']}"):
                st.text_area("My answer", key=f"lab{n}_{v['id']}", height=80)
    with tabs[6]:
        st.markdown(_stu_header())
        sec("Results table")
        key = f"lab_tbl_{n}"
        base = pd.DataFrame({"Run / task": [""] * 5, "Input or change": [""] * 5, "Observed result": [""] * 5, "Matches expectation?": [""] * 5})
        if key not in st.session_state or not isinstance(st.session_state[key], pd.DataFrame):
            st.session_state[key] = base
        edited = st.data_editor(st.session_state[key], num_rows="dynamic", key=f"ed_{n}", **W,
                                column_config={"Matches expectation?": st.column_config.SelectboxColumn(options=["Yes", "No", "Partly"])})
        st.session_state[key] = edited
        report = _lab_report(L)
        c1, c2 = st.columns([1, 1])
        with c1:
            protect.dl("⬇ Download lab report (.md)", report, kind="doc", file_name=f"lab{n}_report.md", type="primary", key=f"dl_rep_{n}", **W)
        with c2:
            done_checkbox(f"L:{n}", "✔ Mark this laboratory completed")
        with st.expander("Preview the report"):
            st.markdown(report)


def _mini_view(lab):
    m = lab["mini"]
    html("<h3 style='margin:4px 0'>Mini Project · Student Records Manager</h3>")
    if m.get("scenario"):
        st.markdown(f'<div class="scenario"><b>Real-life scenario.</b> {ui.esc(m["scenario"])}</div>', unsafe_allow_html=True)
    t = st.tabs(["📋 Requirements", "🏁 Milestones", "🧪 Test plan", "📄 Report"])
    with t[0]:
        for i, r in enumerate(m["requirements"], 1):
            st.checkbox(f"{i}. {r}", key=f"mini_req_{i}")
        got = sum(1 for i in range(1, len(m["requirements"]) + 1) if st.session_state.get(f"mini_req_{i}"))
        st.progress(got / max(1, len(m["requirements"])), text=f"{got} of {len(m['requirements'])} requirements met")
    with t[1]:
        show_table(m["milestones"])
    with t[2]:
        show_table(m["tests"])
        st.caption("Tip: write each test as a small main() or a run with stdin, and record the actual result next to the expected one.")
    with t[3]:
        st.markdown(_stu_header())
        lines = ["# Mini Project: Student Records Manager", "", _stu_header(), "", "## Requirements status", ""]
        for i, r in enumerate(m["requirements"], 1):
            lines.append(f"- [{'x' if st.session_state.get(f'mini_req_{i}') else ' '}] {i}. {r}")
        protect.dl("⬇ Download status report (.md)", "\n".join(lines), kind="doc", file_name="mini_project_status.md", key="dl_mini")


def page_lab():
    content = core.load_content()
    lab = content["labs"]
    html(ui.hero(core.LOGO_B64, "Laboratory Workbook", "Ten guided C++ labs and a mini project — run, observe, answer, and download your report",
                 ["10 labs", "Mini project", "Lab report export"], slim=True))
    options = ["Handbook"] + [f"Lab {L['n']}" for L in lab["labs"]] + ["Mini Project"]
    titles = {f"Lab {L['n']}": L["title"] for L in lab["labs"]}
    if st.session_state.get("lab_sel") not in options:
        st.session_state["lab_sel"] = "Handbook"

    def step(d):
        cur = options.index(st.session_state["lab_sel"])
        st.session_state["lab_sel"] = options[(cur + d) % len(options)]

    a, b, c = st.columns([1, 6, 1])
    a.button("◀ Prev", on_click=step, args=(-1,), key="lab_prev", **W)
    b.selectbox("Laboratory", options, key="lab_sel", label_visibility="collapsed",
                format_func=lambda o: f"{o} · {titles[o]}" if o in titles else ("📖 Handbook: rules, tools, quick reference" if o == "Handbook" else "🏁 Mini Project: Student Records Manager"))
    c.button("Next ▶", on_click=step, args=(1,), key="lab_next", **W)
    sel = st.session_state["lab_sel"]
    if sel == "Handbook":
        _lab_handbook(lab)
    elif sel == "Mini Project":
        _mini_view(lab)
    else:
        _lab_view(next(L for L in lab["labs"] if f"Lab {L['n']}" == sel))


# =====================================================================================
# 200 REAL-LIFE PROJECTS
# =====================================================================================
STL_WORDS = ["vector", "array", "map", "unordered_map", "set", "queue", "stack", "priority_queue", "list", "string",
             "unique_ptr", "sort", "pair", "stringstream", "ifstream", "ofstream", "mt19937"]


def code_metrics(code):
    lines = code.splitlines()
    body = [l for l in lines if l.strip() and not l.strip().startswith("//")]
    classes = set(re.findall(r"\b(?:class|struct)\s+(\w+)", code))
    funcs = set(re.findall(r"^\s*(?:template\s*<[^>]*>\s*)?(?:[\w:<>,\*&]+\s+)+(\w+)\s*\([^;{]*\)\s*(?:const\s*)?(?:override\s*)?\{", code, re.M))
    funcs -= {"if", "for", "while", "switch", "catch", "return"}
    used = [w for w in STL_WORDS if re.search(rf"\b{w}\b", code)]
    return {"Code lines": len(body), "Headers": len(re.findall(r"#include", code)), "Classes / structs": len(classes),
            "Functions (approx.)": len(funcs), "Loops": len(re.findall(r"\b(?:for|while)\b", code)), "Library features": ", ".join(used) or "-"}


def _fill(t, p):
    return t.replace("{title}", p["title"]).replace("{desc}", p["desc"].rstrip("."))


def _project_view(p):
    spec = p["spec"]
    key = f"J:{p['id']}"
    html(f"<h3 style='margin:4px 0'>{p['id']} · {core.esc_md(p['title'])}</h3>"
         + ui.chip(p["category"], "green") + ui.level_chip(p["level"]) + ui.chip(f"Course chapter {p['chapter']}", "gray")
         + ui.chip(f"⏱ {p['time']}", "gray") + (ui.chip("✔ completed", "done") if is_done(key) else ""))
    st.caption(p["desc"])
    t1, t2, t3 = st.tabs(["📋 Analysis", "💻 C++ solution", "▶ Run & results"])
    with t1:
        m = code_metrics(p["code"])
        k = st.columns(4)
        k[0].metric("Code lines", m["Code lines"])
        k[1].metric("Classes / structs", m["Classes / structs"])
        k[2].metric("Loops", m["Loops"])
        k[3].metric("Level", p["level"])
        sec("1 · Problem statement")
        st.markdown(f'<div class="problem">{ui.esc(_fill(spec["problem"], p).replace("**", ""))}</div>', unsafe_allow_html=True)
        l, r = st.columns(2)
        with l:
            sec("2 · Objectives")
            bullets(spec["objectives"], light=True)
            sec("3 · Key C++ concepts")
            bullets(spec["concepts"], light=True)
            sec("4 · Data structures")
            para(spec["ds"], light=True)
        with r:
            sec("5 · Algorithm / design approach")
            numbered(spec["steps"], light=True)
            sec("6 · Complexity")
            st.markdown(f"- **Time:** {core.esc_light(spec['time'])}\n- **Space:** {core.esc_light(spec['space'])}")
        a, b, c = st.columns(3)
        with a:
            sec("7 · Test cases to try")
            bullets(spec["tests"], light=True)
        with b:
            sec("8 · Common pitfalls")
            bullets(spec["pitfalls"], light=True)
        with c:
            sec("9 · Extension ideas")
            bullets(spec["ext"], light=True)
        sec("10 · Real-life relevance")
        st.success(spec["real"])
        with st.expander("🔬 Program structure (measured from the code)"):
            st.dataframe(pd.DataFrame({"Metric": list(m), "Value": [str(v) for v in m.values()]}), hide_index=True, **W)
    with t2:
        slug = re.sub(r"[^a-z0-9]+", "_", p["title"].lower()).strip("_")
        x, y = st.columns([4, 1])
        edit = x.toggle("✏ Edit the code before running", key=f"edit_{p['id']}")
        with y:
            protect.dl("⬇ .cpp", p["code"], file_name=f"{p['id']}_{slug}.cpp", key=f"dl_pr_{p['id']}", **W)
        if edit:
            st.text_area("Editable source", p["code"], height=520, key=f"src_{p['id']}")
        else:
            code_block(p["code"], "cpp")
    with t3:
        code = st.session_state.get(f"src_{p['id']}", p["code"]) if st.session_state.get(f"edit_{p['id']}") else p["code"]
        run_panel(f"proj_{p['id']}", code, show_stdin=True)
    st.write("")
    done_checkbox(key)


def page_projects():
    cat = core.get_catalog()
    html(ui.hero(core.LOGO_B64, "200 Real-life C++ Projects", "20 project families × 10 real-life variants — each with analysis, solution and live results",
                 ["Analysis", "Solution", "Run & verify"], slim=True))
    mode = st.radio("View", ["Project", "Browse table"], horizontal=True, key="proj_mode", label_visibility="collapsed")
    cats = sorted({p["category"] for p in cat})
    f1, f2, f3, f4 = st.columns([1.6, 1.6, 1.2, 1.2])
    q = f1.text_input("Search", key="proj_q", placeholder="queue, bank, graph, sensor …").lower().strip()
    cs = f2.multiselect("Category", cats, key="proj_cat")
    lv = f3.multiselect("Level", ["Beginner", "Intermediate", "Advanced"], key="proj_lvl")
    chs = f4.selectbox("Course chapter", ["All"] + sorted({p["chapter"] for p in cat}), key="proj_ch")

    def keep(p):
        if cs and p["category"] not in cs:
            return False
        if lv and p["level"] not in lv:
            return False
        if chs != "All" and p["chapter"] != chs:
            return False
        if q:
            hay = " ".join([p["title"], p["desc"], p["category"], " ".join(p["concepts"])]).lower()
            return all(w in hay for w in q.split())
        return True

    shown = [p for p in cat if keep(p)]
    if not shown:
        st.warning("No project matches the filters.")
        return
    if mode == "Browse table":
        df = pd.DataFrame([{"ID": p["id"], "Project": p["title"], "Category": p["category"], "Level": p["level"], "Course chapter": p["chapter"],
                            "Time complexity": p["time"], "Done": is_done(f"J:{p['id']}")} for p in shown])
        st.dataframe(df, hide_index=True, height=480, **W)
        c1, c2 = st.columns(2)
        c1.bar_chart(df["Category"].value_counts(), height=220, color="#0F7A36")
        c2.bar_chart(df["Level"].value_counts().reindex(["Beginner", "Intermediate", "Advanced"]).fillna(0), height=220, color="#D9A521")
        protect.dl("⬇ Download the project list (.csv)", df.to_csv(index=False), file_name="projects_index.csv", key="dl_projidx")
        return
    ids = [p["id"] for p in shown]
    by_id = {p["id"]: p for p in cat}
    if st.session_state.get("proj_sel") not in ids:
        st.session_state["proj_sel"] = ids[0]

    def step(d):
        cur = ids.index(st.session_state["proj_sel"])
        st.session_state["proj_sel"] = ids[(cur + d) % len(ids)]

    def surprise():
        st.session_state["proj_sel"] = random.choice(ids)

    a, b, c, d = st.columns([1, 6, 1, 1])
    a.button("◀ Prev", on_click=step, args=(-1,), key="proj_prev", **W)
    b.selectbox("Project", ids, key="proj_sel", label_visibility="collapsed", format_func=lambda i: f"{i} · {by_id[i]['title']}   ({len(ids)} match)" if False else f"{i} · {by_id[i]['title']}")
    c.button("Next ▶", on_click=step, args=(1,), key="proj_next", **W)
    d.button("🎲", on_click=surprise, key="proj_rand", help="Random project", **W)
    st.caption(f"{len(ids)} project(s) match the filters")
    _project_view(by_id[st.session_state["proj_sel"]])
