# -*- coding: utf-8 -*-
"""
engine.py - compile & run C++ code (local g++/clang++ or the online Wandbox compiler),
compare results with the output printed in the book, and batch-verify many programs.
"""
from __future__ import annotations

import difflib
import os
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


def find_compiler():
    for c in ("g++", "clang++", "c++"):
        p = shutil.which(c)
        if p:
            return p
    return None


def _result(**kw):
    base = dict(ok=False, stage="setup", compile_msg="", stdout="", stderr="", returncode=None,
                compile_s=0.0, run_s=0.0, engine="")
    base.update(kw)
    return base


def build_flags(std="c++17", opt="-O2", warnings=True, sanitize=False):
    flags = [f"-std={std}", opt]
    if warnings:
        flags += ["-Wall", "-Wextra"]
    if sanitize:
        flags += ["-fsanitize=address,undefined", "-g"]
    return flags


def _cleanup(path):
    """Remove a temp folder. On Windows the freshly built .exe can stay locked for a moment
    (antivirus scan, handle not yet released), so retry briefly and never raise."""
    for _ in range(10):
        try:
            shutil.rmtree(path)
            return
        except FileNotFoundError:
            return
        except OSError:
            time.sleep(0.3)
    shutil.rmtree(path, ignore_errors=True)


def run_local(code, flags=None, stdin="", timeout=10):
    flags = flags or build_flags()
    cc = find_compiler()
    if not cc:
        return _result(engine="local", compile_msg="No C++ compiler found (g++ / clang++). Install one, "
                                                   "or switch the Run engine to 'Online (Wandbox)'.")
    d = tempfile.mkdtemp(prefix="rsu_cpp_")
    try:
        src = Path(d) / "main.cpp"
        exe = Path(d) / ("main.exe" if os.name == "nt" else "main")
        src.write_text(code, encoding="utf-8")
        t0 = time.perf_counter()
        try:
            cp = subprocess.run([cc, *flags, str(src), "-o", str(exe)], capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            return _result(engine="local", stage="compile", compile_msg="Compilation timed out.")
        t1 = time.perf_counter()
        if cp.returncode != 0:
            return _result(engine="local", stage="compile", compile_msg=cp.stderr, compile_s=t1 - t0)
        try:
            rp = subprocess.run([str(exe)], input=stdin, capture_output=True, text=True, timeout=timeout, cwd=d)
        except subprocess.TimeoutExpired as e:
            out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
            return _result(engine="local", stage="run", compile_msg=cp.stderr, stdout=out,
                           stderr=f"Timed out after {timeout}s", compile_s=t1 - t0, run_s=float(timeout))
        t2 = time.perf_counter()
        return _result(ok=rp.returncode == 0, stage="done", compile_msg=cp.stderr, stdout=rp.stdout, stderr=rp.stderr,
                       returncode=rp.returncode, compile_s=t1 - t0, run_s=t2 - t1, engine="local")
    except Exception as e:  # never let a temp-file or OS problem crash the page
        return _result(engine="local", stage="setup", compile_msg=f"Could not build or run the program: {e}")
    finally:
        _cleanup(d)


def run_wandbox(code, flags=None, stdin="", compiler="gcc-head", timeout=60):
    try:
        import requests
    except ImportError:
        return _result(engine="wandbox", compile_msg="The 'requests' package is required for the online engine "
                                                     "(pip install requests).")
    flags = flags or build_flags()
    flags = [f for f in flags if not f.startswith("-fsanitize") and f != "-g"]
    payload = {"code": code, "compiler": compiler, "options": "warning", "stdin": stdin,
               "compiler-option-raw": "\n".join(flags), "save": False}
    t0 = time.perf_counter()
    try:
        r = requests.post("https://wandbox.org/api/compile.json", json=payload, timeout=timeout)
        r.raise_for_status()
        d = r.json()
    except Exception as e:
        return _result(engine="wandbox", compile_msg=f"Online compiler request failed: {e}")
    dt = time.perf_counter() - t0
    cerr = d.get("compiler_error", "") or ""
    failed = ("error" in cerr.lower() and not d.get("program_output")) or (d.get("status") is None and not d.get("program_output"))
    if failed:
        return _result(engine="wandbox", stage="compile", compile_msg=d.get("compiler_message") or cerr, compile_s=dt)
    try:
        code_ = int(str(d.get("status", "0")) or 0)
    except ValueError:
        code_ = 0
    return _result(ok=code_ == 0, stage="done", compile_msg=cerr, stdout=d.get("program_output", ""),
                   stderr=d.get("program_error", ""), returncode=code_, run_s=dt, engine="wandbox")


def run_code(code, engine, flags, stdin="", timeout=10, wb_compiler="gcc-head"):
    if engine.startswith("Local"):
        return run_local(code, flags, stdin, timeout)
    return run_wandbox(code, flags, stdin, wb_compiler)


# --------------------------------------------------------------------------------------
# Output comparison
# --------------------------------------------------------------------------------------
def norm_lines(text):
    lines = [l.rstrip() for l in (text or "").replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    while lines and not lines[0]:
        lines.pop(0)
    return lines


def compare_output(actual, expected):
    """Return (status, similarity 0-1, unified diff). status: 'exact' | 'spacing' | 'differs'."""
    a, b = norm_lines(actual), norm_lines(expected)
    if a == b:
        return "exact", 1.0, ""
    if " ".join(" ".join(a).split()) == " ".join(" ".join(b).split()):
        return "spacing", 1.0, ""
    ratio = difflib.SequenceMatcher(None, a, b).ratio()
    diff = "\n".join(difflib.unified_diff(b, a, "book output", "your run", lineterm="", n=1))
    return "differs", ratio, diff


# --------------------------------------------------------------------------------------
# Batch verification
# --------------------------------------------------------------------------------------
def verify_many(items, flags, workers=4, progress=None, timeout=10):
    """items: list of dict(id, group, title, code, stdin='', expected=None, expect_fail=False)."""
    rows = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(run_local, it["code"], flags, it.get("stdin", ""), timeout): it for it in items}
        for i, f in enumerate(as_completed(futs), 1):
            it, r = futs[f], f.result()
            if it.get("expect_fail"):
                status = "PASS (expected error)" if r["stage"] == "compile" else "FAIL"
            elif r["stage"] == "compile":
                status = "COMPILE ERROR"
            elif not r["ok"]:
                status = "RUNTIME FAIL"
            elif it.get("expected"):
                state, ratio, _ = compare_output(r["stdout"], it["expected"])
                status = {"exact": "PASS", "spacing": "PASS (spacing only)"}.get(state, f"PASS (output differs {ratio:.0%})")
            else:
                status = "PASS" if r["stdout"].strip() else "NO OUTPUT"
            rows.append({"Group": it["group"], "ID": it["id"], "Title": it["title"], "Status": status,
                         "Compile (s)": round(r["compile_s"], 2), "Run (s)": round(r["run_s"], 3),
                         "Warnings": "yes" if r["compile_msg"].strip() and r["stage"] != "compile" else "no"})
            if progress:
                progress(i / len(items), f"{i}/{len(items)} checked")
    rows.sort(key=lambda x: (x["Group"], x["ID"]))
    return rows
