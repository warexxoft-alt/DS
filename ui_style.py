# -*- coding: utf-8 -*-
"""ui_style.py - RSU-branded theme (CSS) and small HTML helpers for the Streamlit app."""
from __future__ import annotations

import base64
import html
from pathlib import Path

GREEN = "#0F7A36"
GREEN_DEEP = "#094D22"
GOLD = "#D9A521"
NAVY = "#25306B"


def b64(path):
    return base64.b64encode(Path(path).read_bytes()).decode()


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  --rsu-green: #0F7A36;
  --rsu-green-deep: #094D22;
  --rsu-gold: #D9A521;
  --rsu-navy: #25306B;
  --card-bg: rgba(128,128,128,.07);
  --card-border: rgba(128,128,128,.22);
}
html, body, [class*="css"], .stApp { font-family: 'Inter', 'Segoe UI', Roboto, system-ui, sans-serif; }
code, pre, .stCode, [data-testid="stCode"] * { font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace !important; }
.block-container { padding-top: 1.2rem; padding-bottom: 3rem; max-width: 1280px; }
footer {visibility: hidden;}
#MainMenu {visibility: visible;}

/* ---------- hero ---------- */
.hero {
  position: relative; overflow: hidden; border-radius: 20px; padding: 26px 30px; margin-bottom: 18px;
  background: radial-gradient(1200px 300px at 105% -40%, rgba(217,165,33,.35), transparent 60%),
              linear-gradient(115deg, #094D22 0%, #0F7A36 55%, #17894a 100%);
  color: #fff; box-shadow: 0 10px 30px rgba(9,77,34,.28);
  display: flex; align-items: center; gap: 22px; flex-wrap: wrap;
}
.hero::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 5px;
  background: linear-gradient(90deg, #D9A521, #f2d675 50%, #D9A521); }
.hero img.crest { width: 86px; height: 86px; border-radius: 50%; border: 3px solid #D9A521;
  background: #fff; box-shadow: 0 6px 18px rgba(0,0,0,.35); flex: 0 0 auto; }
.hero h1 { margin: 0; font-size: 1.85rem; font-weight: 800; letter-spacing: -.3px; color: #fff !important; padding: 0; }
.hero .sub { margin-top: 4px; font-size: 1rem; opacity: .92; color: #fff; }
.hero .pills { margin-top: 10px; display: flex; gap: 8px; flex-wrap: wrap; }
.hero .pill { background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.3); padding: 3px 12px;
  border-radius: 999px; font-size: .78rem; font-weight: 600; color: #fff; backdrop-filter: blur(4px); }
.hero.slim { padding: 16px 24px; }
.hero.slim img.crest { width: 54px; height: 54px; }
.hero.slim h1 { font-size: 1.35rem; }

/* ---------- cards & tiles ---------- */
.tile { border: 1px solid var(--card-border); border-radius: 16px; padding: 16px 18px; background: var(--card-bg);
  transition: transform .15s ease, box-shadow .15s ease; height: 100%; }
.tile:hover { transform: translateY(-2px); box-shadow: 0 8px 22px rgba(0,0,0,.12); }
.tile .num { font-size: 2.1rem; font-weight: 800; line-height: 1.1; color: var(--rsu-green); }
.tile .lbl { font-size: .82rem; font-weight: 600; opacity: .8; text-transform: uppercase; letter-spacing: .5px; margin-top: 2px; }
.tile .sub { font-size: .8rem; opacity: .65; margin-top: 4px; }
.card { border: 1px solid var(--card-border); border-radius: 16px; padding: 16px 20px; background: var(--card-bg); margin-bottom: 12px; min-height: 128px; }
.card h4 { margin: 0 0 6px 0; }
.problem { border-left: 5px solid var(--rsu-green); background: rgba(15,122,54,.08); border-radius: 12px; padding: 14px 18px; margin: 6px 0 14px 0; }
.scenario { border-left: 5px solid var(--rsu-gold); background: rgba(217,165,33,.10); border-radius: 12px; padding: 12px 18px; margin: 8px 0 14px 0; }
.answer { border-left: 5px solid var(--rsu-navy); background: rgba(80,100,220,.08); border-radius: 12px; padding: 12px 18px; margin: 8px 0; }
.sechead { font-weight: 700; font-size: 1.02rem; margin: 18px 0 6px 0; display: flex; align-items: center; gap: 8px; }
.sechead::before { content: ""; width: 5px; height: 1.1em; border-radius: 3px; background: linear-gradient(var(--rsu-green), var(--rsu-gold)); display: inline-block; }

/* ---------- chips ---------- */
.chip { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: .76rem; font-weight: 600; margin: 0 6px 4px 0;
  border: 1px solid transparent; }
.chip.green { background: rgba(34,165,88,.16); color: #22A558; border-color: rgba(34,165,88,.35); }
.chip.gold  { background: rgba(217,165,33,.18); color: #C8941A; border-color: rgba(217,165,33,.4); }
.chip.blue  { background: rgba(59,130,246,.15); color: #4B8DF5; border-color: rgba(59,130,246,.35); }
.chip.red   { background: rgba(239,68,68,.15); color: #EF5757; border-color: rgba(239,68,68,.35); }
.chip.gray  { background: rgba(128,128,128,.15); border-color: rgba(128,128,128,.3); }
.chip.done  { background: #22A558; color: #fff; }

/* ---------- tabs ---------- */
button[data-baseweb="tab"] { font-weight: 600; padding-left: 14px; padding-right: 14px; }
button[data-baseweb="tab"][aria-selected="true"] { color: var(--rsu-green) !important; }
div[data-baseweb="tab-highlight"] { background-color: var(--rsu-green) !important; height: 3px !important; border-radius: 3px; }

/* ---------- widgets ---------- */
.stButton > button, .stDownloadButton > button { border-radius: 10px; font-weight: 600; }
.stButton > button[kind="primary"] { background: linear-gradient(135deg, #0F7A36, #138f41); border: none; box-shadow: 0 3px 10px rgba(15,122,54,.35); }
.stButton > button[kind="primary"]:hover { filter: brightness(1.08); }
[data-testid="stCode"] { border-radius: 12px; border: 1px solid var(--card-border); }
[data-testid="stMetric"] { background: var(--card-bg); border: 1px solid var(--card-border); border-radius: 12px; padding: 10px 14px; }
[data-testid="stExpander"] { border-radius: 12px; border: 1px solid var(--card-border); }
[data-testid="stExpander"] summary { font-weight: 600; }
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] { border-right: 1px solid var(--card-border); }
section[data-testid="stSidebar"] .block-container { padding-top: 1rem; }
.brand { display: flex; align-items: center; gap: 12px; padding: 6px 4px 12px 4px; border-bottom: 2px solid var(--rsu-gold); margin-bottom: 10px; }
.brand img { width: 52px; height: 52px; border-radius: 50%; border: 2px solid var(--rsu-gold); background: #fff; }
.brand .t1 { font-weight: 800; font-size: 1.0rem; line-height: 1.15; color: var(--rsu-green); }
.brand .t2 { font-size: .74rem; opacity: .75; font-weight: 500; }
section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 2px; }
section[data-testid="stSidebar"] label[data-baseweb="radio"] { padding: 8px 12px; border-radius: 10px; width: 100%; margin: 0; cursor: pointer; transition: background .12s; }
section[data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-child { display: none; }
section[data-testid="stSidebar"] label[data-baseweb="radio"]:hover { background: rgba(15,122,54,.10); }
section[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) { background: linear-gradient(90deg, rgba(15,122,54,.22), rgba(15,122,54,.06)); box-shadow: inset 4px 0 0 var(--rsu-green); }
section[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) p { font-weight: 700; color: var(--rsu-green); }
section[data-testid="stSidebar"] label[data-baseweb="radio"] p { font-size: .93rem; }

/* ---- radio markup of newer Streamlit versions ---- */
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] { padding: 8px 12px; border-radius: 10px; width: 100%; cursor: pointer; transition: background .12s; margin: 0; }
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child { display: none; }
section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:hover { background: rgba(15,122,54,.10); }
section[data-testid="stSidebar"] label[data-testid="stRadioOption"][data-selected="true"] { background: linear-gradient(90deg, rgba(15,122,54,.22), rgba(15,122,54,.05)); box-shadow: inset 4px 0 0 var(--rsu-green); }
section[data-testid="stSidebar"] label[data-testid="stRadioOption"][data-selected="true"] p { font-weight: 700; color: var(--rsu-green); }
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] p { font-size: .93rem; }

/* main-area radios become pill selectors */
[data-testid="stMain"] label[data-testid="stRadioOption"] > div > div:first-child { display: none; }
[data-testid="stMain"] label[data-testid="stRadioOption"] { border: 1px solid var(--card-border); border-radius: 999px; padding: 3px 16px; background: var(--card-bg);
  cursor: pointer; margin-right: 6px; transition: all .12s; }
[data-testid="stMain"] label[data-testid="stRadioOption"]:hover { border-color: var(--rsu-green); }
[data-testid="stMain"] label[data-testid="stRadioOption"][data-selected="true"] { background: var(--rsu-green); border-color: var(--rsu-green); }
[data-testid="stMain"] label[data-testid="stRadioOption"][data-selected="true"] p { color: #fff !important; font-weight: 600; }
[data-testid="stMain"] label[data-testid="stRadioOption"] p { font-size: .9rem; }

/* ---------- misc ---------- */
.kbd { font-family: 'JetBrains Mono', monospace; font-size: .8rem; padding: 1px 6px; border-radius: 6px; border: 1px solid var(--card-border); background: var(--card-bg); }
.muted { opacity: .7; font-size: .85rem; }
.banner-ok   { border-radius: 12px; padding: 10px 16px; background: rgba(34,165,88,.14); border: 1px solid rgba(34,165,88,.4); font-weight: 600; }
.banner-warn { border-radius: 12px; padding: 10px 16px; background: rgba(217,165,33,.14); border: 1px solid rgba(217,165,33,.45); font-weight: 600; }
.banner-bad  { border-radius: 12px; padding: 10px 16px; background: rgba(239,68,68,.12); border: 1px solid rgba(239,68,68,.4); font-weight: 600; }
.footer-note { text-align: center; opacity: .55; font-size: .78rem; margin-top: 30px; }
</style>
"""


def esc(s):
    return html.escape(str(s))


def chip(text, kind="gray"):
    return f'<span class="chip {kind}">{esc(text)}</span>'


def level_chip(level):
    kind = {"UG Core": "green", "Adv UG + PG ext": "gold", "UG + PG ext": "blue",
            "Beginner": "green", "Intermediate": "blue", "Advanced": "gold"}.get(level, "gray")
    return chip(level, kind)


def hero(logo_b64, title, subtitle="", pills=(), slim=False):
    pills_html = "".join(f'<span class="pill">{esc(p)}</span>' for p in pills)
    return f"""<div class="hero{' slim' if slim else ''}">
      <img class="crest" src="data:image/png;base64,{logo_b64}" alt="RSU crest"/>
      <div><h1>{esc(title)}</h1><div class="sub">{esc(subtitle)}</div>
      <div class="pills">{pills_html}</div></div></div>"""


def tile(num, label, sub=""):
    s = f'<div class="sub">{esc(sub)}</div>' if sub else ""
    return f'<div class="tile"><div class="num">{esc(num)}</div><div class="lbl">{esc(label)}</div>{s}</div>'


def section(title):
    return f'<div class="sechead">{esc(title)}</div>'
