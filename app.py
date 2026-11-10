# -*- coding: utf-8 -*-
"""
RSU C++ Practical Studio  -  Data Structures & Algorithms with C++ (CPE 661)

Run:   pip install -r requirements.txt
       streamlit run app.py
"""
import json

import streamlit as st
from PIL import Image

from pathlib import Path

ASSETS = Path(__file__).parent / "assets"
st.set_page_config(page_title="RSU C++ Practical Studio", page_icon=Image.open(ASSETS / "favicon.png"), layout="wide",
                   initial_sidebar_state="expanded")

import core  # noqa: E402  (must come after set_page_config)
import engine  # noqa: E402
import pages1  # noqa: E402
import pages2  # noqa: E402
import pages3  # noqa: E402
import protect  # noqa: E402
import ui_style as ui  # noqa: E402

st.markdown(ui.CSS, unsafe_allow_html=True)
st.session_state.setdefault("nav_page", core.PAGES[0])

DISPATCH = {
    core.PAGE_HOME: pages1.page_home,
    core.PAGE_MAP: pages1.page_map,
    core.PAGE_BOOK: pages1.page_book,
    core.PAGE_REVIEW: pages1.page_review,
    core.PAGE_NOTES: pages2.page_notes,
    core.PAGE_LAB: pages2.page_lab,
    core.PAGE_PROJ: pages2.page_projects,
    core.PAGE_PLAY: pages3.page_play,
    core.PAGE_VERIFY: pages3.page_verify,
    core.PAGE_ABOUT: pages3.page_about,
}

STUDENT_KEYS = ["stu_name", "stu_matric", "stu_level", "stu_session"]


def sidebar():
    with st.sidebar:
        st.markdown(f"""<div class="brand"><img src="data:image/png;base64,{core.LOGO_B64}"/>
            <div><div class="t1">RSU C++ Studio</div><div class="t2">CPE 661 · Data Structures &amp; Algorithms</div></div></div>""",
                    unsafe_allow_html=True)
        st.radio("Navigate", core.PAGES, key="nav_page", label_visibility="collapsed")
        st.divider()
        st.text_input("🔎 Search everything", key="gsearch", placeholder="stack, tax, BST, Lab 4 …")

        with st.expander("⚙️ Compiler settings"):
            has_local = engine.find_compiler() is not None
            engines = ["Local compiler (g++/clang++)", "Online (Wandbox)"]
            if "set_engine" not in st.session_state:
                st.session_state["set_engine"] = engines[0] if has_local else engines[1]
            st.radio("Run engine", engines, key="set_engine")
            if st.session_state["set_engine"].startswith("Local") and not has_local:
                st.error("No local compiler found — choose Online or install g++.")
            st.selectbox("C++ standard", ["c++17", "c++20", "c++14", "c++23"], key="set_std", index=0)
            st.selectbox("Optimisation", ["-O0", "-O1", "-O2", "-O3"], key="set_opt", index=2)
            st.checkbox("Warnings (-Wall -Wextra)", value=True, key="set_warn")
            st.checkbox("Sanitizers (address, undefined)", value=False, key="set_san", help="Local engine only. Slower, catches memory errors.")
            st.slider("Run timeout (s)", 2, 30, 10, key="set_timeout")
            if st.session_state["set_engine"].startswith("Online"):
                st.text_input("Wandbox compiler", "gcc-head", key="set_wb")

        with st.expander("💾 Progress"):
            done = sorted(core.done_set())
            payload = {"done": done, "student": {k: st.session_state.get(k, "") for k in STUDENT_KEYS}}
            st.caption(f"{len(done)} item(s) marked completed")
            st.download_button("⬇ Save progress", json.dumps(payload, indent=1), file_name="rsu_cpp_progress.json", **core.W)
            up = st.file_uploader("Restore progress", type="json", key="prog_up", label_visibility="collapsed")
            if up is not None:
                sig = (up.name, up.size)
                if st.session_state.get("prog_sig") != sig:
                    try:
                        data = json.loads(up.getvalue().decode("utf-8"))
                        core.done_set().update(data.get("done", []))
                        for k, v in data.get("student", {}).items():
                            if k in STUDENT_KEYS and v:
                                st.session_state[k] = v
                        st.session_state["prog_sig"] = sig
                        st.success("Progress restored.")
                    except Exception as e:  # noqa: BLE001
                        st.error(f"Could not read that file: {e}")
        protect.sidebar_panel()
        st.markdown("<div class='footer-note'>Rivers State University<br>C++ Practical Studio</div>", unsafe_allow_html=True)


sidebar()
query = (st.session_state.get("gsearch") or "").strip()
if query:
    pages3.page_search(query)
else:
    DISPATCH[st.session_state["nav_page"]]()

protect.apply()      # content-protection layer (CSS + JS); keep last so it sees the final page state
