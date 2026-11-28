# ui.py
# The look of Baousala: reusable design pieces (banners, cards, numbers, footer).
# The colors are AUI's official colors, taken from aui.ma.
# CSS is the language that styles web pages; we put it in one place so every page looks the same.

import html
import json

import streamlit as st

INDIGO = "#201747"   # AUI deep indigo: titles, banners
GREEN = "#1A5632"    # AUI green: buttons, accents
GOLD = "#F7C668"     # AUI gold: highlights
SLATE = "#425B76"    # AUI slate blue: secondary text

CSS = """
<style>
/* Arabic font for the word بوصلة */
@import url("https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600&display=swap");

/* Page width: like university websites, keep text in a comfortable column */
.block-container { max-width: 1180px; padding-top: 1.2rem; padding-bottom: 2rem; }

/* Small emergency strip at the top of every page */
.bz-strip { display:flex; flex-wrap:wrap; gap:.4rem 1.2rem; align-items:center; justify-content:space-between;
  background:#F3F4F8; border-radius:.75rem; padding:.45rem 1rem; font-size:.88rem; color:#425B76; margin-bottom:1rem; }
.bz-strip b { color:#C2531A; }

/* Big banner (hero) */
.bz-hero { position:relative; overflow:hidden; border-radius:1.25rem; padding:3rem 3rem 2.6rem; margin-bottom:1.2rem;
  background: radial-gradient(circle at 85% 20%, rgba(247,198,104,.18) 0, transparent 45%),
              linear-gradient(135deg, #201747 0%, #2a2163 60%, #1A5632 140%); color:#fff; }
.bz-hero::after { content:""; position:absolute; right:-90px; bottom:-120px; width:340px; height:340px; border-radius:50%;
  border:46px solid rgba(255,255,255,.05); }
.bz-eyebrow { letter-spacing:.16em; text-transform:uppercase; font-size:.76rem; font-weight:700; color:#F7C668; }
.bz-hero h1 { font-family:'Lora', Georgia, serif; color:#fff !important; font-size:3.3rem; line-height:1.08;
  margin:.45rem 0 .7rem; padding:0; font-weight:700; }
.bz-hero p { color:rgba(255,255,255,.84); font-size:1.15rem; line-height:1.55; max-width:660px; margin:0; }
.bz-ar { font-family:'Noto Naskh Arabic', serif; color:#F7C668; font-weight:600; margin-left:.5rem; font-size:.8em; }
.bz-small { padding:1.8rem 2.2rem 1.6rem; }
.bz-small h1 { font-size:2.3rem; }
.bz-small p { font-size:1.02rem; }

/* Row of key numbers */
.bz-stats { display:grid; grid-template-columns:repeat(4, 1fr); gap:1rem; margin:.4rem 0 1.6rem; }
.bz-stat { background:#F3F4F8; border-radius:.9rem; padding:1.05rem 1.2rem; border-left:4px solid #1A5632; }
.bz-stat b { display:block; font-family:'Lora', Georgia, serif; font-size:2rem; color:#201747; line-height:1.05; }
.bz-stat span { color:#425B76; font-size:.9rem; }

/* Section titles */
.bz-kicker { color:#1A5632; text-transform:uppercase; letter-spacing:.14em; font-size:.74rem; font-weight:700; margin-top:1.8rem; }
.bz-section { font-family:'Lora', Georgia, serif; color:#201747; font-size:1.9rem; font-weight:600; margin:.15rem 0 .9rem; }

/* Feature cards: every container whose key starts with "card" */
[class*="st-key-card"] { background:#fff; transition:box-shadow .2s ease, transform .2s ease; }
[class*="st-key-card"]:hover { box-shadow:0 12px 32px rgba(32,23,71,.10); transform:translateY(-2px); }
.bz-icon { width:46px; height:46px; border-radius:12px; background:#EEF4F0; display:flex; align-items:center;
  justify-content:center; font-size:1.45rem; margin-bottom:.7rem; }
.bz-card-title { font-family:'Lora', Georgia, serif; font-size:1.3rem; color:#201747; font-weight:600; margin:0 0 .3rem; }
.bz-card-text { color:#425B76; font-size:.96rem; line-height:1.5; min-height:4.4em; margin:0; }

/* "How it works" steps */
.bz-steps { display:grid; grid-template-columns:repeat(4, 1fr); gap:1rem; }
.bz-step { border-top:3px solid #F7C668; padding-top:.8rem; }
.bz-step i { font-style:normal; display:inline-flex; width:30px; height:30px; border-radius:50%; background:#201747; color:#F7C668;
  align-items:center; justify-content:center; font-weight:700; font-size:.9rem; margin-bottom:.4rem; }
.bz-step b { display:block; color:#201747; font-size:1.02rem; margin-bottom:.2rem; }
.bz-step span { color:#425B76; font-size:.93rem; line-height:1.45; }

/* Privacy promise box */
.bz-promise { background:#201747; color:#fff; border-radius:1rem; padding:1.6rem 1.8rem; margin-top:1.8rem; }
.bz-promise h3 { font-family:'Lora', Georgia, serif; color:#F7C668 !important; margin:0 0 .4rem; padding:0; font-size:1.45rem; }
.bz-promise p { color:rgba(255,255,255,.85); margin:0; line-height:1.55; }

/* Footer */
.bz-footer { color:#425B76; font-size:.88rem; border-top:1px solid #E2E5EE; margin-top:2.5rem; padding-top:1rem; }

/* Chat bubbles a bit softer */
[data-testid="stChatMessage"] { border-radius:1rem; font-family:"Public Sans", "Noto Naskh Arabic", sans-serif; }
/* Arabic is written right to left: each paragraph picks its own direction from its first letters */
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li { unicode-bidi:plaintext; text-align:start; }

/* Password strength bar + checklist (see password_meter below) */
.bz-pw { margin:-.2rem 0 .7rem; font-size:.86rem; color:#425B76; }
.bz-pw-top { display:flex; align-items:center; gap:.7rem; }
.bz-pw-bar { flex:1; height:6px; border-radius:3px; background:#E2E5EE; overflow:hidden; }
.bz-pw-bar span { display:block; height:100%; width:0; background:#C2531A; transition:width .2s ease, background .2s ease; }
.bz-pw-word { min-width:6.5rem; text-align:right; color:#201747; font-weight:600; }
.bz-pw-rules { list-style:none; margin:.45rem 0 0; padding:0; display:grid; grid-template-columns:1fr 1fr; gap:.15rem 1rem; }
.bz-pw-rules li { margin:0; padding:0; }
.bz-pw-rules li::before { content:"○"; display:inline-block; width:1.3em; color:#9AA3B5; }
.bz-pw-rules li.ok { color:#1A5632; }
.bz-pw-rules li.ok::before { content:"✓"; color:#1A5632; font-weight:700; }

/* Phones and small screens */
@media (max-width: 820px) {
  .bz-stats, .bz-steps, .bz-pw-rules { grid-template-columns:repeat(2, 1fr); }
  .bz-hero { padding:2rem 1.5rem; } .bz-hero h1 { font-size:2.3rem; }
}
</style>
"""


def apply_style():
    """Add our CSS to the page. Called once in app.py, so it applies to every page."""
    st.markdown(CSS, unsafe_allow_html=True)


def emergency_strip():
    """Small bar at the top of every page with the emergency numbers (from the AUI Student Handbook)."""
    st.markdown(
        '<div class="bz-strip"><span>🚑 <b>Emergency:</b> Campus Security 05 35 86 22 22 (Ext. 2222) · '
        'Health Center Ext. 2057</span><span>Baousala · AUI student compass</span></div>',
        unsafe_allow_html=True)


def hero(eyebrow, title, subtitle, arabic=""):
    """The big banner at the top of the home page."""
    arabic_html = f'<span class="bz-ar">{arabic}</span>' if arabic else ""
    st.markdown(f'<div class="bz-hero"><div class="bz-eyebrow">{eyebrow}</div>'
                f'<h1>{title}{arabic_html}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def page_header(eyebrow, title, subtitle):
    """A smaller banner at the top of the other pages."""
    st.markdown(f'<div class="bz-hero bz-small"><div class="bz-eyebrow">{eyebrow}</div>'
                f'<h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def stats(items):
    """A row of key numbers. items = [(number, label), ...]"""
    cells = "".join(f'<div class="bz-stat"><b>{number}</b><span>{label}</span></div>' for number, label in items)
    st.markdown(f'<div class="bz-stats">{cells}</div>', unsafe_allow_html=True)


def section(kicker, title):
    """A small green label above a big serif section title."""
    st.markdown(f'<div class="bz-kicker">{kicker}</div><div class="bz-section">{title}</div>', unsafe_allow_html=True)


def card_text(icon, title, text):
    """The inside of a feature card (use it inside st.container(border=True, key="card_...")."""
    st.markdown(f'<div class="bz-icon">{icon}</div><div class="bz-card-title">{title}</div>'
                f'<p class="bz-card-text">{text}</p>', unsafe_allow_html=True)


def steps(items):
    """Numbered steps side by side. items = [(title, text), ...]"""
    cells = "".join(f'<div class="bz-step"><i>{n}</i><b>{t}</b><span>{x}</span></div>'
                    for n, (t, x) in enumerate(items, start=1))
    st.markdown(f'<div class="bz-steps">{cells}</div>', unsafe_allow_html=True)


def promise(title, text):
    """The dark privacy box."""
    st.markdown(f'<div class="bz-promise"><h3>{title}</h3><p>{text}</p></div>', unsafe_allow_html=True)


# The strength bar updates on every key press. Streamlit only sends a text box's value to Python when you press
# Enter or click away, so this part runs in the browser (JavaScript). It's only a helper for the student:
# the real check happens again on the server (accounts.password_problems) when the form is sent.
PASSWORD_METER_JS = """
<script>
(function () {
  // [rules met (at least), word, bar color]
  var LEVELS = [[0, "Weak", "#C2531A"], [3, "Almost there", "#D98A1E"], [5, "Strong", "#1A5632"]];
  function update(box, value) {
    var rules = JSON.parse(box.getAttribute("data-rules"));
    var items = box.querySelectorAll("li");
    var met = 0;
    rules.forEach(function (pattern, i) {
      var ok = new RegExp(pattern).test(value);
      items[i].classList.toggle("ok", ok);
      if (ok) { met++; }
    });
    var level = LEVELS[0];
    LEVELS.forEach(function (l) { if (met >= l[0]) { level = l; } });
    var word = level[1];
    if (!value) { word = "Start typing"; }
    else if (met === rules.length && value.length >= 12) { word = "Very strong"; }
    var bar = box.querySelector(".bz-pw-bar span");
    bar.style.width = (100 * met / rules.length) + "%";
    bar.style.background = level[2];
    box.querySelector(".bz-pw-word").textContent = word;
  }
  window.bzPasswordMeter = update;
  // One listener for the whole page: whenever a text box changes, update the bar that watches that box's label.
  if (!window.bzPasswordMeterOn) {
    window.bzPasswordMeterOn = true;
    document.addEventListener("input", function (event) {
      var label = event.target && event.target.getAttribute && event.target.getAttribute("aria-label");
      if (!label) { return; }
      document.querySelectorAll(".bz-pw").forEach(function (box) {
        if (box.getAttribute("data-for") === label) { window.bzPasswordMeter(box, event.target.value); }
      });
    }, true);
  }
  // Show the current value right away (for example after a form was sent with a mistake)
  document.querySelectorAll(".bz-pw").forEach(function (box) {
    var input = document.querySelector('input[aria-label="' + box.getAttribute("data-for") + '"]');
    if (input) { update(box, input.value); }
  });
})();
</script>
"""


def password_meter(for_label):
    """A strength bar + checklist under the password box whose label is `for_label` (e.g. "New password")."""
    import accounts   # the rules live in accounts.py (one list for the browser and the server)
    labels = "".join(f"<li>{html.escape(label)}</li>" for label, _ in accounts.PASSWORD_RULES)
    patterns = html.escape(json.dumps([pattern for _, pattern in accounts.PASSWORD_RULES]), quote=True)
    st.html(f'<div class="bz-pw" data-for="{html.escape(for_label, quote=True)}" data-rules="{patterns}">'
            f'<div class="bz-pw-top"><div class="bz-pw-bar"><span></span></div>'
            f'<b class="bz-pw-word" aria-live="polite">Start typing</b></div>'
            f'<ul class="bz-pw-rules">{labels}</ul></div>' + PASSWORD_METER_JS,
            unsafe_allow_javascript=True)
