# RSU C++ Practical Studio
Data Structures & Algorithms with C++ (CPE 661) — Rivers State University

One Streamlit app that integrates **every exercise, problem and solution** from the course documents with the
**200 real-life C++ projects**, an illustrated lecture-note reader, a laboratory workbook and a live compiler.

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```
A C++ compiler (g++ / clang++ / MinGW) is needed for local runs. Without one, choose **Online (Wandbox)** in the sidebar
(*Compiler settings*).

## What is inside
| Section | Content |
|---|---|
| Home | Dashboard, progress, resources per chapter |
| Course Map | CPE 661 outline (12 chapters) linked to problems, notes, labs and projects |
| Textbook Problems | 129 problems: statement, solution, program, printed output, analysis, run & compare with the book; concept notes and C++ tutorial notes |
| Review & Practice | Chapter 1–3 summaries, 18 review questions with model answers, 12 practice exercises with runnable appendix solutions; lecture-note exercises + answer guide |
| Lecture Notes | Illustrated chapters 1–5, 32 figures, code examples, integrated-lab material |
| Laboratory | Handbook, 10 labs (procedure, program, stdin presets, observations, tasks, viva, results table) and the mini project; downloadable lab report |
| 200 Real-life Projects | 20 families × 10 variants with full analysis, solution and results |
| Playground | Editor that can load any program in the studio |
| Verify & Export | Batch-compile all 352 programs; download all source code as a ZIP |
| Assessment & About | Level classification, marking rubric, editorial notes |

## Content protection (sidebar → 🔒 Content protection)
On by default. Options: block copy / selection / right-click / drag; block printing (Ctrl+P and the browser menu give a blank page);
screenshot deterrent (page is covered when the window loses focus, on PrintScreen, Win+Shift+S, Cmd+Shift+3/4/5; clipboard cleared);
a tiled watermark with name, matric number and time (set under Laboratory → Handbook → My details); developer-tool shortcuts blocked;
code/output download buttons removed (lab reports and progress files stay available).

Instructor controls (environment variables, or `admin_pin` in `.streamlit/secrets.toml`):
```bash
set RSU_PROTECT=on          # initial state: on | off
set RSU_ADMIN_PIN=2468      # lock the options behind a PIN so students cannot switch protection off
streamlit run app.py
```
**Limits:** a web page cannot stop a phone camera, a screen recorder or some OS capture tools, and a determined user can
bypass browser-side measures with developer tools. The measures deter casual copying and make any captured image traceable.

## Files
- `app.py` – entry point (navigation, sidebar, settings)
- `pages1.py`, `pages2.py`, `pages3.py` – the pages
- `core.py`, `engine.py`, `ui_style.py` – shared helpers, compile/run engine, RSU theme
- `protect.py` – content-protection layer
- `catalog200.py` – the 200 projects
- `data/content.json` – extracted course content; `assets/` – RSU crest and lecture figures
- `tools/` – extraction scripts (`python tools/build_content.py <folder-with-docx>`) to rebuild `content.json`
- `.streamlit/config.toml` – theme (light, RSU green). Use the ⋮ menu → Settings to switch to dark.
