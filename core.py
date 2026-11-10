# -*- coding: utf-8 -*-
"""core.py - shared data loading, session state, run panel and rendering helpers."""
from __future__ import annotations

import inspect
import io
import json
import re
import zipfile
from pathlib import Path

import pandas as pd
import streamlit as st

import catalog200
import engine
import protect
import ui_style as ui

# Streamlit >= 1.49 uses width="stretch"; older versions use **W
W = {"width": "stretch"} if "width" in inspect.signature(st.button).parameters else {"use_container_width": True}

APP_DIR = Path(__file__).parent
ASSETS = APP_DIR / "assets"
LOGO_B64 = ui.b64(ASSETS / "rsu_logo.png")

PAGES = [
    "🏠  Home",
    "🗺️  Course Map",
    "📘  Textbook Problems",
    "📝  Review & Practice",
    "🖼️  Lecture Notes",
    "🧪  Laboratory",
    "🧩  200 Real-life Projects",
    "💻  Playground",
    "✅  Verify & Export",
    "🎓  Assessment & About",
]
PAGE_HOME, PAGE_MAP, PAGE_BOOK, PAGE_REVIEW, PAGE_NOTES, PAGE_LAB, PAGE_PROJ, PAGE_PLAY, PAGE_VERIFY, PAGE_ABOUT = PAGES


# --------------------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading course content ...")
def load_content():
    return json.loads((APP_DIR / "data" / "content.json").read_text(encoding="utf-8"))


@st.cache_resource(show_spinner="Building the 200-project catalogue ...")
def get_catalog():
    cat = catalog200.build_catalog()
    for p in cat:
        p["chapter"] = catalog200.COURSE_CHAPTER[p["arch"]]
    return cat


def figure_path(name):
    return ASSETS / "figures" / name


# --------------------------------------------------------------------------------------
# Navigation & progress state
# --------------------------------------------------------------------------------------
def goto(page, **state):
    """Use only as an on_click callback."""
    st.session_state["nav_page"] = page
    st.session_state["gsearch"] = ""
    for k, v in state.items():
        st.session_state[k] = v


def nav_button(label, page, key, **state):
    st.button(label, key=key, on_click=goto, args=(page,), kwargs=state, **W)


def done_set():
    return st.session_state.setdefault("done", set())


def is_done(k):
    return k in done_set()


def _toggle_done(k):
    s = done_set()
    s.discard(k) if k in s else s.add(k)


def done_checkbox(k, label="✔ Mark as completed"):
    st.checkbox(label, value=is_done(k), key=f"done_{k}", on_change=_toggle_done, args=(k,))


# --------------------------------------------------------------------------------------
# Compiler settings (sidebar) -> flags
# --------------------------------------------------------------------------------------
DEFAULTS = dict(engine="Local compiler (g++/clang++)", std="c++17", opt="-O2", warn=True, san=False, timeout=10, wb="gcc-head")


def settings():
    for k, v in DEFAULTS.items():
        st.session_state.setdefault(f"set_{k}", v)
    return {k: st.session_state[f"set_{k}"] for k in DEFAULTS}


def flags():
    s = settings()
    return engine.build_flags(s["std"], s["opt"], s["warn"], s["san"])


# --------------------------------------------------------------------------------------
# Rendering helpers
# --------------------------------------------------------------------------------------
_MD_SPECIAL = re.compile(r"([\\`*_{}\[\]<>#$~|])")


def esc_md(t):
    return _MD_SPECIAL.sub(r"\\\1", t)


_MD_LIGHT = re.compile(r"([$<>])")


def esc_light(t):
    """Escape only what breaks rendering ($ math, html) - keeps `code` and **bold** working."""
    return _MD_LIGHT.sub(r"\\\1", t)


def para(t, light=False):
    st.markdown((esc_light if light else esc_md)(t))


def paras(lst, light=False):
    for t in lst:
        para(t, light)


def bullets(lst, light=False):
    f = esc_light if light else esc_md
    st.markdown("\n".join(f"- {f(t)}" for t in lst))


def numbered(lst, light=False):
    f = esc_light if light else esc_md
    st.markdown("\n".join(f"{i}. {f(t)}" for i, t in enumerate(lst, 1)))


def html(h):
    st.markdown(h, unsafe_allow_html=True)


def sec(title):
    html(ui.section(title))


def code_block(text, lang="cpp", key=None):
    try:
        st.code(text, language=lang, line_numbers=len(text.splitlines()) > 3)
    except TypeError:
        st.code(text, language=lang)


def lang_of(text):
    head = "\n".join(text.splitlines()[:3])
    return "c" if ("stdio.h" in text[:300] or "C17" in head or "C11" in head) and "iostream" not in text[:300] else "cpp"


def rows_to_df(rows):
    if not rows:
        return pd.DataFrame()
    head = [h or f"col{i}" for i, h in enumerate(rows[0])]
    seen, cols = {}, []
    for h in head:
        n = seen.get(h, 0)
        seen[h] = n + 1
        cols.append(h if n == 0 else f"{h} ({n + 1})")
    width = len(cols)
    body = [(r + [""] * width)[:width] for r in rows[1:]]
    return pd.DataFrame(body, columns=cols)


def show_table(rows, caption=None):
    if caption:
        st.caption(caption)
    df = rows_to_df(rows)
    if len(df):
        st.dataframe(df, hide_index=True, **W)


def parse_tables(stdout):
    groups, cur = [], []
    for line in stdout.splitlines():
        s = line.strip()
        if s and set(s) <= set("-=+ "):
            continue
        cols = re.split(r"\s{2,}", s) if s else []
        if len(cols) >= 3 and (not cur or len(cols) == len(cur[0])):
            cur.append(cols)
        else:
            if len(cur) >= 3:
                groups.append(cur)
            cur = [cols] if len(cols) >= 3 else []
    if len(cur) >= 3:
        groups.append(cur)
    return [rows_to_df(g) for g in groups]


# --------------------------------------------------------------------------------------
# Run panel
# --------------------------------------------------------------------------------------
def render_result(res, expected=None, expect_fail=False, key="r"):
    if res["ok"]:
        html('<div class="banner-ok">✅ Program finished successfully</div>')
    elif res["stage"] == "compile":
        if expect_fail:
            html('<div class="banner-ok">✅ The compiler rejected this program, exactly as the book predicts</div>')
        else:
            html('<div class="banner-bad">❌ Compilation failed — see the “Compiler messages” tab</div>')
    elif res["stage"] == "setup":
        html('<div class="banner-bad">⚠️ Cannot run: no compiler available</div>')
    else:
        html(f'<div class="banner-bad">❌ Program ended abnormally (exit code {res["returncode"]})</div>')
    st.write("")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Exit code", "–" if res["returncode"] is None else res["returncode"])
    c2.metric("Compile time", f"{res['compile_s']:.2f} s")
    c3.metric("Run time", f"{res['run_s']:.3f} s")
    c4.metric("Output lines", len(res["stdout"].splitlines()))

    names = ["📟 Output"]
    if expected:
        names.append("⚖️ Check vs book")
    names += ["📊 Table view", "🛠 Compiler messages"]
    tabs = st.tabs(names)
    i = 0
    with tabs[i]:
        if res["stdout"]:
            st.code(res["stdout"], language="text")
            protect.dl("⬇ Download output", res["stdout"], file_name="output.txt", key=f"dl_{key}")
        else:
            st.caption("The program printed nothing.")
        if res["stderr"].strip():
            st.warning("stderr")
            st.code(res["stderr"], language="text")
    if expected:
        i += 1
        with tabs[i]:
            if not res["ok"]:
                st.caption("Run the program successfully to compare.")
            else:
                state, ratio, diff = engine.compare_output(res["stdout"], expected)
                if state == "exact":
                    html('<div class="banner-ok">✅ Your run reproduces the printed output exactly</div>')
                elif state == "spacing":
                    html('<div class="banner-ok">✅ Same output — only spacing differs (typesetting in the book)</div>')
                else:
                    html(f'<div class="banner-warn">≈ {ratio:.0%} of lines agree — small differences are normal '
                         f'(addresses, timing, platform).</div>')
                    st.code(diff or "(no line diff)", language="diff")
                st.caption("Output printed in the book")
                st.code(expected, language="text")
    i += 1
    with tabs[i]:
        tabs_df = parse_tables(res["stdout"])
        if tabs_df:
            st.caption("Best-effort conversion of column-aligned output.")
            for t in tabs_df:
                st.dataframe(t, hide_index=True, **W)
        else:
            st.caption("No column-aligned table found in this output.")
    i += 1
    with tabs[i]:
        if res["compile_msg"].strip():
            st.code(res["compile_msg"], language="text")
        else:
            st.caption("No compiler warnings or errors. ✔")


def run_panel(key, code, stdin="", expected=None, show_stdin=True, expect_fail=False, button="▶ Compile & run"):
    s = settings()
    if show_stdin:
        stdin = st.text_area("Program input (stdin) — one value per line", stdin, key=f"stdin_{key}", height=68,
                             help="Programs that call cin read from here. Most samples need no input.")
    fl = flags()
    ck = (key, code, stdin, tuple(fl), s["engine"], s["wb"])
    cache = st.session_state.setdefault("run_cache", {})
    if st.button(button, type="primary", key=f"run_{key}"):
        with st.spinner("Compiling and running …"):
            cache[ck] = engine.run_code(code, s["engine"], fl, stdin, s["timeout"], s["wb"])
    res = cache.get(ck)
    if res is None:
        st.caption("Press the button to compile and run this program. "
                   f"Flags: `{' '.join(fl)}`")
        return None
    render_result(res, expected, expect_fail, key)
    return res


# --------------------------------------------------------------------------------------
# Book problem helpers
# --------------------------------------------------------------------------------------
def problem_programs(p):
    """Return list of dicts(code, expected, label, expect_fail) for a textbook problem."""
    blocks = p["blocks"]
    progs = []
    kinds = [b["kind"] for b in blocks]
    has_shell = "shell" in kinds
    code_idx = [i for i, b in enumerate(blocks) if b["kind"] == "code"]
    for n, i in enumerate(code_idx):
        outs, j = [], i + 1
        while j < len(blocks) and blocks[j]["kind"] in ("output",):
            outs.append(blocks[j]["text"])
            j += 1
        label = f"Program {n + 1}" if len(code_idx) > 1 else "Program"
        fail = False
        if has_shell and len(code_idx) > 1:
            if n == 0:
                label, fail = "Buggy program (fails to compile)", True
            elif n == len(code_idx) - 1:
                label = "Corrected program"
        progs.append({"code": blocks[i]["text"], "expected": "\n".join(outs) or None, "label": label, "expect_fail": fail})
    return progs


BLOCK_LABELS = {"code": "💻 Program", "output": "📟 Output printed in the book", "shell": "🖥 Terminal session",
                "diagram": "🧭 Pseudocode / flowchart"}


def all_sources(content, catalog):
    """Collect every runnable program in the studio for verification / export."""
    items = []
    for p in content["problems"]:
        for n, pr in enumerate(problem_programs(p), 1):
            items.append(dict(group="Textbook problems", id=f"{p['id']}" + (f"-{n}" if n > 1 else ""), title=p["title"],
                              code=pr["code"], expected=pr["expected"], expect_fail=pr["expect_fail"], stdin=""))
    for ch, r in content["review"].items():
        for i, e in enumerate(r["exercises"], 1):
            if e["runnable"]:
                items.append(dict(group="Practice solutions", id=f"Ch{ch}-Ex{i}", title=e["title"], code=e["runnable"], stdin=""))
    for L in content["labs"]["labs"]:
        if L["code"]:
            exp = L["expected"][0] if L["expected"] else {}
            items.append(dict(group="Laboratory", id=f"Lab{L['n']}", title=L["title"], code=L["code"],
                              stdin=exp.get("stdin", ""), expected=exp.get("text")))
    for p in catalog:
        items.append(dict(group="200 Projects", id=p["id"], title=p["title"], code=p["code"], stdin=""))
    return items


def zip_everything(content, catalog):
    buf = io.BytesIO()
    slug = lambda s: re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:50]
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        index = ["group,id,title,file"]
        for it in all_sources(content, catalog):
            folder = {"Textbook problems": "textbook", "Practice solutions": "practice", "Laboratory": "labs", "200 Projects": "projects"}[it["group"]]
            name = f"{folder}/{it['id'].replace('/', '_')}_{slug(it['title'])}.cpp"
            z.writestr(f"cpp_studio_code/{name}", it["code"])
            index.append(f'{it["group"]},{it["id"]},"{it["title"]}",{name}')
        z.writestr("cpp_studio_code/INDEX.csv", "\n".join(index))
        z.writestr("cpp_studio_code/build_all.sh",
                   '#!/bin/sh\nfor f in */*.cpp; do g++ -std=c++17 -O2 "$f" -o "${f%.cpp}" 2>/dev/null && echo "built $f" || echo "SKIP $f"; done\n')
    return buf.getvalue()


# --------------------------------------------------------------------------------------
# Search index
# --------------------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def search_index():
    content = load_content()
    cat = get_catalog()
    idx = []
    for p in content["problems"]:
        idx.append(dict(kind="Textbook problem", id=p["id"], title=p["title"], page=PAGE_BOOK, sel={"book_sel": p["id"], "book_mode": "Problems", "book_ch": "All", "book_secf": "All", "book_lvl": [], "book_q": "", "book_hide": False},
                        text=" ".join([p["id"], p["title"], p["section_title"], p["statement"], " ".join(p["solution"])]).lower()))
    for ch in content["chapters"]:
        for s in ch["sections"]:
            body = " ".join(b.get("text", "") for b in s["concept"])
            idx.append(dict(kind="Concept notes", id=s["id"], title=s["title"], page=PAGE_BOOK,
                            sel={"book_mode": "Concepts & tutorials", "con_ch": ch["num"], "con_sec": s["id"]}, text=(s["title"] + " " + body).lower()))
    for ch, r in content["review"].items():
        for i, q in enumerate(r["questions"], 1):
            idx.append(dict(kind="Review question", id=f"Ch{ch}-Q{i}", title=q["q"][:90], page=PAGE_REVIEW, sel={"rev_ch": int(ch)},
                            text=(q["q"] + " " + q["answer"]).lower()))
        for i, e in enumerate(r["exercises"], 1):
            idx.append(dict(kind="Practice exercise", id=f"Ch{ch}-Ex{i}", title=e["title"] or e["text"][:80], page=PAGE_REVIEW,
                            sel={"rev_ch": int(ch)}, text=(e["text"] + " " + e["explanation"]).lower()))
    for ch in content["notes"]["chapters"]:
        body = []
        for s in ch["sections"]:
            body.append(s["title"])
            body += [b.get("text", "") for b in s["blocks"]]
        idx.append(dict(kind="Lecture notes", id=f"Ch{ch['num']}", title=ch["title"], page=PAGE_NOTES, sel={"note_ch": ch["num"]},
                        text=(ch["title"] + " " + " ".join(body)).lower()))
    for L in content["labs"]["labs"]:
        idx.append(dict(kind="Laboratory", id=f"Lab {L['n']}", title=L["title"], page=PAGE_LAB, sel={"lab_sel": f"Lab {L['n']}"},
                        text=(L["title"] + " " + " ".join(L["background"]) + " " + L["scenario"]).lower()))
    for p in cat:
        idx.append(dict(kind="Real-life project", id=p["id"], title=p["title"], page=PAGE_PROJ, sel={"proj_sel": p["id"], "proj_q": "", "proj_cat": [], "proj_lvl": [], "proj_ch": "All", "proj_mode": "Project"},
                        text=" ".join([p["title"], p["desc"], p["category"], " ".join(p["concepts"])]).lower()))
    return idx
