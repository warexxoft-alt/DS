# -*- coding: utf-8 -*-
"""
protect.py - content-protection options for the RSU C++ Practical Studio.

What this can and cannot do
---------------------------
A web page cannot technically *prevent* a screenshot (phone cameras, OS capture tools, screen recorders and
remote-desktop software sit outside the browser). What it can do is make casual copying, printing and capturing
hard, and make any leaked image traceable:

  * copy / cut / select / right-click / drag are blocked, and Streamlit's own copy & toolbar buttons are hidden
  * printing is blocked (Ctrl+P, the browser menu and the print stylesheet all give a blank page)
  * screenshot deterrent: the page is covered when the window loses focus (snipping tools), on PrintScreen,
    Win+Shift+S and macOS Cmd+Shift+3/4/5, and the clipboard is cleared
  * a tiled watermark with the student's name, matric number and a time stamp covers the page, so any captured
    image can be traced back to its owner
  * optional: download buttons for code and output are removed (lab reports and progress files stay available)

Instructor control
------------------
  RSU_PROTECT=on|off      initial state (default: on)
  RSU_ADMIN_PIN=<pin>     if set, the options are locked behind this PIN (env var or .streamlit/secrets.toml
                          key `admin_pin`), so students cannot switch protection off from the sidebar.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import streamlit as st

import ui_style as ui

ASSETS = Path(__file__).parent / "assets"
_LOGO = ui.b64(ASSETS / "rsu_logo_160.png") if (ASSETS / "rsu_logo_160.png").exists() else ""

DEFAULTS = dict(on=True, copy=True, strict=False, print=True, shot=True, mark=True, dev=True, nodl=True)
LABELS = {
    "copy": "Block copy, selection, right-click & drag",
    "strict": "Strict: also block copying from editors and answer boxes",
    "print": "Block printing",
    "shot": "Screenshot deterrent (cover page when the window loses focus / PrintScreen)",
    "mark": "Watermark every page with name, matric no. and time",
    "dev": "Block developer-tool & view-source shortcuts",
    "nodl": "Remove code / output download buttons",
}


def _admin_pin():
    pin = os.environ.get("RSU_ADMIN_PIN", "")
    if not pin:
        try:
            pin = str(st.secrets.get("admin_pin", ""))
        except Exception:  # no secrets file
            pin = ""
    return pin


def settings():
    master_default = os.environ.get("RSU_PROTECT", "on").lower() not in ("off", "0", "false", "no")
    st.session_state.setdefault("prot_on", master_default)
    for k, v in DEFAULTS.items():
        if k != "on":
            st.session_state.setdefault(f"prot_{k}", v)
    return {k: st.session_state[f"prot_{k}"] for k in DEFAULTS}


def locked():
    """True when a PIN is configured and has not been entered in this session."""
    pin = _admin_pin()
    return bool(pin) and not st.session_state.get("prot_unlocked", False)


def sidebar_panel():
    """Render the options (sidebar expander)."""
    p = settings()
    pin = _admin_pin()
    with st.expander(("🔒 Content protection — ON" if p["on"] else "🔓 Content protection — off")):
        if pin and not st.session_state.get("prot_unlocked", False):
            st.caption("Protection options are locked by the instructor.")
            entered = st.text_input("Instructor PIN", type="password", key="prot_pin_in", label_visibility="collapsed",
                                    placeholder="Instructor PIN")
            if entered and entered == pin:
                st.session_state["prot_unlocked"] = True
                st.rerun()
            elif entered:
                st.error("Wrong PIN.")
            return
        st.toggle("Enable content protection", key="prot_on")
        if st.session_state["prot_on"]:
            for k in ("copy", "strict", "print", "shot", "mark", "dev", "nodl"):
                st.checkbox(LABELS[k], key=f"prot_{k}")
            st.caption("Watermark text is taken from **Laboratory → Handbook → My details**.")
        if pin:
            st.button("Lock options", on_click=lambda: st.session_state.update(prot_unlocked=False), key="prot_lock")
        st.caption("A web page cannot stop a phone camera or an OS-level capture tool. These measures deter casual copying and "
                   "make leaked images traceable through the watermark.")


# ---------------------------------------------------------------------------------------------
# Python-side gating of downloads
# ---------------------------------------------------------------------------------------------
def downloads_blocked(kind="code"):
    p = settings()
    return bool(p["on"] and p["nodl"] and kind == "code")


def dl(label, data, kind="code", **kw):
    """st.download_button that disappears (becomes a disabled button) when protection blocks code downloads.
    kind='code' is blocked by protection; kind='doc' (lab reports, progress, verification reports) is always allowed."""
    if downloads_blocked(kind):
        keep = {k: v for k, v in kw.items() if k in ("type", "width", "use_container_width")}
        st.button(f"🔒 {label}", disabled=True, key=f"off_{kw.get('key', label)}", help="Downloads of code and output are disabled "
                  "by content protection.", **keep)
        return False
    return st.download_button(label, data, **kw)


# ---------------------------------------------------------------------------------------------
# CSS + JavaScript
# ---------------------------------------------------------------------------------------------
def _css(p):
    css = []
    if p["copy"]:
        css.append("""
        .stApp, .stApp * { -webkit-user-select: none !important; user-select: none !important; -webkit-touch-callout: none !important; }
        .stApp input, .stApp textarea { -webkit-user-select: text !important; user-select: text !important; }
        .stApp img { -webkit-user-drag: none !important; user-drag: none !important; }
        [data-testid="stElementToolbar"], [data-testid="stElementToolbarButton"], [data-testid="stBaseButton-elementToolbar"],
        [data-testid="stCodeCopyButton"], [data-testid="StyledFullScreenButton"] { display: none !important; }
        """)
    if p["print"]:
        css.append("@media print { html, body, .stApp, #root { display: none !important; visibility: hidden !important; } }")
    css.append("div[data-testid='stElementContainer']:has(iframe[srcdoc*='rsuGuardOff']), "
               "div[data-testid='stElementContainer']:has(iframe[height='0']) { display: none !important; }")
    return "<style>" + "\n".join(css) + "</style>"


_JS = r"""
<script>
(function () {
  var P, D;
  try { P = window.parent; D = P.document; var probe = D.body; } catch (e) { return; }
  try { if (P.__rsuGuardOff) P.__rsuGuardOff(); } catch (e) {}
  var CFG = __CFG__;
  var offs = [], timers = [], builders = [];
  function on(t, ev, fn) { t.addEventListener(ev, fn, true); offs.push(function () { t.removeEventListener(ev, fn, true); }); }
  function isField(el) { return !!(el && el.closest && el.closest('input, textarea, [contenteditable="true"]')); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function stop(e) { e.preventDefault(); e.stopPropagation(); if (e.stopImmediatePropagation) e.stopImmediatePropagation(); }

  function keep(id, build) {            // create an element and re-create it if someone removes it
    function make() {
      var old = D.getElementById(id); if (old) old.remove();
      var el = build(); el.id = id; D.body.appendChild(el); return el;
    }
    builders.push({ id: id, make: make });
    return make();
  }

  var toastEl, toastT;
  function toast(msg) {
    if (!toastEl || !D.body.contains(toastEl)) {
      toastEl = D.createElement('div'); toastEl.id = 'rsu-toast';
      toastEl.setAttribute('style', 'position:fixed;left:50%;bottom:28px;transform:translateX(-50%);z-index:2147483500;background:#094D22;color:#fff;' +
        'padding:9px 18px;border-radius:999px;font:600 13px Inter,Segoe UI,sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.35);border:1px solid #D9A521;display:none');
      D.body.appendChild(toastEl);
    }
    toastEl.textContent = '🔒 ' + msg; toastEl.style.display = 'block';
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.style.display = 'none'; }, 1600);
  }

  // ---------- cover (screenshot / print deterrent) ----------
  var covered = false, coverT;
  var cover = keep('rsu-cover', function () {
    var el = D.createElement('div');
    el.setAttribute('style', 'position:fixed;top:0;left:0;right:0;bottom:0;z-index:2147483600;display:none;align-items:center;justify-content:center;' +
      'flex-direction:column;background:#0b1f13;color:#fff;font:600 22px/1.4 Inter,Segoe UI,sans-serif;text-align:center;padding:24px');
    el.innerHTML = (CFG.logo ? '<img src="data:image/png;base64,' + CFG.logo + '" style="width:92px;height:92px;border-radius:50%;border:3px solid #D9A521;background:#fff;margin-bottom:16px">' : '') +
      '<div>🔒 Protected content</div><div style="font-weight:400;font-size:14px;opacity:.8;margin-top:6px">Click this window to continue. Capturing, copying and printing of course material are disabled.</div>';
    return el;
  });
  function showCover(ms) {
    cover = D.getElementById('rsu-cover') || cover; cover.style.display = 'flex'; covered = true;
    clearTimeout(coverT);
    if (ms) coverT = setTimeout(function () { if (D.hasFocus()) hideCover(); }, ms);
  }
  function hideCover() { cover = D.getElementById('rsu-cover') || cover; cover.style.display = 'none'; covered = false; }

  if (CFG.shot) {
    on(P, 'blur', function () { showCover(); });
    on(P, 'focus', function () { hideCover(); });
    on(D, 'visibilitychange', function () { if (D.hidden) showCover(); else if (D.hasFocus()) hideCover(); });
  }
  if (CFG.print) {
    on(P, 'beforeprint', function () { showCover(); });
    on(P, 'afterprint', function () { hideCover(); });
  }

  // ---------- keyboard ----------
  on(D, 'keydown', function (e) {
    var k = (e.key || '').toLowerCase(), c = e.ctrlKey || e.metaKey, field = isField(e.target);
    if (CFG.copy) {
      if (c && (k === 'c' || k === 'x') && (!field || CFG.strict)) { stop(e); toast('Copying is disabled'); return; }
      if (c && k === 'a' && !field) { stop(e); return; }
      if (c && k === 's') { stop(e); toast('Saving the page is disabled'); return; }
    }
    if (CFG.print && c && k === 'p') { stop(e); toast('Printing is disabled'); return; }
    if (CFG.dev && (e.key === 'F12' || (c && e.shiftKey && (k === 'i' || k === 'j' || k === 'c')) || (c && k === 'u'))) { stop(e); return; }
    if (CFG.shot && ((e.metaKey && e.shiftKey && (k === 's' || k === '3' || k === '4' || k === '5')) || e.key === 'PrintScreen')) {
      showCover(2500);
    }
  });
  on(D, 'keyup', function (e) {
    if (CFG.shot && (e.key === 'PrintScreen' || e.code === 'PrintScreen')) {
      try { P.navigator.clipboard.writeText('Screenshots are disabled for this content.'); } catch (x) {}
      showCover(2500); toast('Screenshots are disabled');
    }
  });

  // ---------- clipboard & selection ----------
  if (CFG.copy) {
    ['copy', 'cut'].forEach(function (ev) {
      on(D, ev, function (e) {
        if (isField(e.target) && !CFG.strict) return;
        stop(e); try { e.clipboardData.setData('text/plain', ''); } catch (x) {} toast('Copying is disabled');
      });
    });
    on(D, 'contextmenu', function (e) { if (!(isField(e.target) && !CFG.strict)) { stop(e); toast('Right-click is disabled'); } });
    on(D, 'dragstart', function (e) { stop(e); });
    on(D, 'selectstart', function (e) { if (!isField(e.target)) e.preventDefault(); });
  }

  // ---------- watermark ----------
  if (CFG.mark) {
    var stamp = new Date().toLocaleString();
    var line1 = CFG.wm, line2 = stamp + '  ·  RSU C++ Studio';
    var w = Math.max(430, Math.round(Math.max(line1.length, line2.length) * 9.4) + 60), h = 250;
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + w + '" height="' + h + '"><g transform="rotate(-26 ' + (w / 2) + ' ' + (h / 2) + ')">' +
      '<text x="14" y="112" font-family="Arial,Helvetica,sans-serif" font-size="16" font-weight="700" fill="#6b6b6b">' + esc(line1) + '</text>' +
      '<text x="14" y="136" font-family="Arial,Helvetica,sans-serif" font-size="12" fill="#6b6b6b">' + esc(line2) + '</text></g></svg>';
    var url = 'url("data:image/svg+xml;utf8,' + encodeURIComponent(svg) + '")';
    keep('rsu-wm', function () {
      var el = D.createElement('div');
      el.setAttribute('style', 'position:fixed;top:0;left:0;right:0;bottom:0;pointer-events:none;z-index:2147482000;opacity:.17;' +
        'background-image:' + url + ';background-repeat:repeat;');
      return el;
    });
  }

  // ---------- tamper check: put removed overlays back ----------
  timers.push(setInterval(function () {
    builders.forEach(function (b) { if (!D.getElementById(b.id)) { b.make(); } });
    if (CFG.shot && !D.hasFocus() && !covered) showCover();
  }, 1200));

  P.__rsuGuardOff = function () {
    offs.forEach(function (f) { try { f(); } catch (e) {} });
    timers.forEach(clearInterval);
    ['rsu-cover', 'rsu-wm', 'rsu-toast'].forEach(function (id) { var el = D.getElementById(id); if (el) el.remove(); });
  };
})();
</script>
"""


def _watermark_text():
    g = lambda k: (st.session_state.get(k, "") or "").strip()
    parts = [x for x in (g("stu_name"), g("stu_matric"), g("stu_session")) if x]
    return "  ·  ".join(parts) if parts else "RSU · CPE 661 · Protected course material"


def apply():
    """Call once per run, near the end of app.py."""
    p = settings()
    if not p["on"]:
        # make sure a previous (protected) run's guards are removed
        _run_js("(function(){try{var P=window.parent;if(P.__rsuGuardOff)P.__rsuGuardOff();}catch(e){}})();")
        return
    st.markdown(_css(p), unsafe_allow_html=True)
    cfg = dict(copy=p["copy"], strict=p["strict"], print=p["print"], shot=p["shot"], mark=p["mark"], dev=p["dev"],
               wm=_watermark_text(), logo=_LOGO)
    js = _JS.replace("__CFG__", json.dumps(cfg)).replace("<script>", "").replace("</script>", "")
    _run_js(js)


def _run_js(js):
    doc = f"<!doctype html><html><body><script>{js}</script></body></html>"
    if hasattr(st, "iframe"):                       # Streamlit >= 1.6x: st.components.v1.html is deprecated
        st.iframe(doc, height=1)
    else:
        import streamlit.components.v1 as components
        components.html(doc, height=0)
