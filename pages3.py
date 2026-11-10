# -*- coding: utf-8 -*-
"""pages3.py - Playground, Verify & Export, Assessment & About, global search."""
from __future__ import annotations

import os
import re

import pandas as pd
import streamlit as st

import core
import engine
import protect
import ui_style as ui
from core import W, bullets, code_block, html, nav_button, para, paras, run_panel, sec, show_table

STARTERS = {
    "Hello, C++": '#include <iostream>\nint main() {\n    std::cout << "Hello from the RSU C++ Studio!\\n";\n    return 0;\n}\n',
    "Read numbers (stdin)": '#include <iostream>\nusing namespace std;\nint main() {\n    int a, b;\n    cout << "Enter two integers: ";\n    if (!(cin >> a >> b)) { cout << "Invalid input\\n"; return 1; }\n    cout << "Sum = " << a + b << "\\nProduct = " << a * b << "\\n";\n}\n',
    "Vector & sort": '#include <algorithm>\n#include <iostream>\n#include <vector>\nusing namespace std;\nint main() {\n    vector<int> v = {42, 7, 19, 3, 88, 25};\n    sort(v.begin(), v.end());\n    for (int x : v) cout << x << " ";\n    cout << "\\nmin=" << v.front() << " max=" << v.back() << "\\n";\n}\n',
    "Struct & class": '#include <iostream>\n#include <string>\nusing namespace std;\nstruct Student { string name; double score; };\nclass Register {\n    Student s[3];\n    int n = 0;\npublic:\n    void add(const Student& x) { if (n < 3) s[n++] = x; }\n    double mean() const { double t = 0; for (int i = 0; i < n; ++i) t += s[i].score; return n ? t / n : 0; }\n};\nint main() {\n    Register r;\n    r.add({"Ada", 72.5});\n    r.add({"Bayo", 64});\n    cout << "Mean = " << r.mean() << "\\n";\n}\n',
}


def page_play():
    content, cat = core.load_content(), core.get_catalog()
    html(ui.hero(core.LOGO_B64, "C++ Playground", "Write, load or modify any program from the studio and run it instantly",
                 ["Editor", "stdin", "Local or online compiler"], slim=True))
    sources = core.all_sources(content, cat)
    groups = ["Starter templates"] + sorted({s["group"] for s in sources}, key=lambda g: ["Textbook problems", "Practice solutions", "Laboratory", "200 Projects"].index(g))
    a, b, c = st.columns([1.2, 2.6, 0.8])
    grp = a.selectbox("Load from", groups, key="play_grp")
    if grp == "Starter templates":
        names = list(STARTERS)
        pick = b.selectbox("Program", names, key="play_item_s")
        code = STARTERS[pick]
        stdin = "6 7\n" if pick.startswith("Read") else ""
    else:
        items = [s for s in sources if s["group"] == grp]
        by = {s["id"]: s for s in items}
        pick = b.selectbox("Program", list(by), key=f"play_item_{grp}", format_func=lambda i: f"{i} · {by[i]['title']}")
        code, stdin = by[pick]["code"], by[pick].get("stdin", "")

    def load(code_, stdin_):
        st.session_state["play_code"] = code_
        st.session_state["stdin_playground"] = stdin_

    c.write("")
    c.button("⤵ Load into editor", on_click=load, args=(code, stdin), key="play_load", type="primary", **W)
    st.session_state.setdefault("play_code", STARTERS["Hello, C++"])
    st.text_area("Editor", key="play_code", height=420)
    run_panel("playground", st.session_state["play_code"], stdin=st.session_state.get("stdin_playground", ""))
    protect.dl("⬇ Save as .cpp", st.session_state["play_code"], file_name="playground.cpp", key="dl_play")


def page_verify():
    content, cat = core.load_content(), core.get_catalog()
    html(ui.hero(core.LOGO_B64, "Verify & Export", "Compile and run every program in the studio, then download all source code",
                 ["Batch verification", "ZIP export", "Progress file"], slim=True))
    sources = core.all_sources(content, cat)
    by_group = pd.Series([s["group"] for s in sources]).value_counts()
    cols = st.columns(len(by_group))
    for col, (g, n) in zip(cols, by_group.items()):
        col.markdown(ui.tile(n, g), unsafe_allow_html=True)
    st.write("")
    t1, t2 = st.tabs(["🧪 Batch verify", "📦 Export"])
    with t1:
        if engine.find_compiler() is None:
            st.warning("Batch verification needs a local C++ compiler (g++ / clang++). Install one and reload.")
        else:
            groups = st.multiselect("Groups to verify", list(by_group.index), default=list(by_group.index)[:3])
            workers = st.slider("Parallel workers", 1, max(2, os.cpu_count() or 2), min(4, os.cpu_count() or 2))
            todo = [s for s in sources if s["group"] in groups]
            if st.button(f"🧪 Verify {len(todo)} programs", type="primary") and todo:
                bar = st.progress(0.0, text="Starting …")
                rows = engine.verify_many(todo, core.flags(), workers=workers, progress=lambda f, t: bar.progress(f, text=t),
                                          timeout=core.settings()["timeout"])
                bar.empty()
                st.session_state["verify_rows"] = rows
            rows = st.session_state.get("verify_rows")
            if rows:
                df = pd.DataFrame(rows)
                ok = int(df["Status"].str.startswith("PASS").sum())
                m = st.columns(3)
                m[0].metric("Passed", f"{ok} / {len(df)}")
                m[1].metric("Output differs slightly", int(df["Status"].str.contains("differs|spacing").sum()))
                m[2].metric("Failed", int((~df["Status"].str.startswith("PASS")).sum()))
                summary = df.assign(Passed=df["Status"].str.startswith("PASS")).groupby("Group")["Passed"].agg(["sum", "count"]).rename(columns={"sum": "Passed", "count": "Total"})
                st.dataframe(summary, **W)
                bad = df[~df["Status"].str.startswith("PASS")]
                if len(bad):
                    st.error("Programs needing attention")
                    st.dataframe(bad, hide_index=True, **W)
                with st.expander("Full report"):
                    st.dataframe(df, hide_index=True, height=420, **W)
                protect.dl("⬇ Download report (.csv)", df.to_csv(index=False), kind="doc", file_name="verify_report.csv", key="dl_verify")
            st.caption("“Output differs slightly” means the program runs but its output differs a little from the printed book "
                       "(typesetting, addresses or platform-dependent values).")
    with t2:
        st.markdown("**All source code** — textbook problems, practice solutions, labs and the 200 projects, in one ZIP with an index and a build script.")
        if protect.downloads_blocked("code"):
            st.info("🔒 Downloading source code is disabled by content protection. Ask your instructor if you need the files.")
        else:
            protect.dl("⬇ Download every program (.zip)", core.zip_everything(content, cat), file_name="rsu_cpp_studio_code.zip",
                       mime="application/zip", type="primary", key="dl_zip")
        st.markdown("**Progress** — save your completion ticks and restore them later from the sidebar’s Progress box.")


def page_about():
    content = core.load_content()
    cl = content["classification"]
    html(ui.hero(core.LOGO_B64, "Assessment & About", "Level classification, marking rubric and how this studio was assembled",
                 ["Undergraduate", "Postgraduate extension"], slim=True))
    t1, t2, t3, t4 = st.tabs(["🎓 Level classification", "📊 Marking rubric", "🧾 Editorial notes", "ℹ️ About this studio"])
    with t1:
        l, r = st.columns(2)
        with l:
            sec("Undergraduate expectations")
            bullets(cl["undergrad"])
        with r:
            sec("Postgraduate extension expectations")
            bullets(cl["postgrad"])
        sec("Classification map")
        show_table(cl["map"])
        sec("Problem level counts")
        df = pd.Series([p["level_full"] for p in content["problems"]]).value_counts().rename("Problems")
        st.bar_chart(df, height=220, color="#0F7A36")
    with t2:
        rows = []
        for line in cl["rubric"]:
            m = re.match(r"(.*?)\s+—\s+(\d+)%", line)
            if m:
                rows.append((m.group(1), int(m.group(2))))
        if rows:
            st.bar_chart(pd.DataFrame(rows, columns=["Criterion", "Weight %"]).set_index("Criterion"), height=260, color="#D9A521")
        bullets(cl["rubric"])
        sec("Laboratory marking scheme")
        show_table(content["labs"]["front"]["marking"])
    with t3:
        sec("Scope")
        paras(content["app_intro"])
        sec("Recommendations for the manuscript")
        bullets(content["recommendations"])
    with t4:
        sec("What is inside")
        bullets([
            "**129 textbook problems** (chapters 1, 2, 3, 5, 7, 8, 9, 11) with statements, solution approach, programs, printed output and analysis.",
            "**Concept notes and C++ tutorial notes** for every textbook section, with runnable examples.",
            "**Review questions, practice exercises and appendix solutions** for chapters 1–3 (12 solutions made runnable), plus the lecture-note exercises with answer guide.",
            "**Illustrated lecture notes** for chapters 1–5 with all 32 figures.",
            "**Laboratory workbook**: 10 labs, mini project, handbook, report generator.",
            "**200 real-life C++ projects** generated from 20 tested families, each with analysis.",
        ])
        sec("Quality checks")
        bullets([
            "Every program compiles with `g++ -std=c++17`; the Verify page repeats this on your machine.",
            "Textbook programs reproduce the printed output (a few differ only in spacing or platform-dependent values).",
            "The one intentionally broken program (Problem 1.4.1) is labelled and expected to fail.",
        ])
        st.caption("Outputs involving addresses, sizes or timing are platform-dependent and may differ on your system.")


def page_search(q):
    idx = core.search_index()
    words = q.lower().split()
    hits = [h for h in idx if all(w in h["text"] or w in h["title"].lower() for w in words)]
    html(ui.hero(core.LOGO_B64, "Search results", f"“{q}” — {len(hits)} match(es) across the whole studio", ["Clear the sidebar search to go back"], slim=True))
    if not hits:
        st.info("Nothing found. Try a shorter or different keyword.")
        return
    kinds = pd.Series([h["kind"] for h in hits]).value_counts()
    html("".join(ui.chip(f"{k} · {n}", "green") for k, n in kinds.items()))
    for i, h in enumerate(hits[:60]):
        a, b, c = st.columns([1.4, 6, 1.1])
        a.markdown(ui.chip(h["kind"], "blue"), unsafe_allow_html=True)
        b.markdown(f"**{core.esc_md(h['id'])}** · {core.esc_md(h['title'])}")
        with c:
            nav_button("Open →", h["page"], f"srch_{i}", **h["sel"])
    if len(hits) > 60:
        st.caption(f"Showing the first 60 of {len(hits)} results — refine your search to narrow them.")
