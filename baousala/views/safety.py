# views/safety.py
# Safety: one tap shows campus security's contact and what to do.
# It never replaces calling for help. The contact and steps come from data/safety.md,
# which the team writes from AUI's official information.

import streamlit as st

import helpers
import ui

ui.page_header("Safety", "Someone sick or injured?", "Call campus security first. Baousala never replaces calling for help.")
# Big call buttons. On a phone, "tel:" links open the dialer with the number ready.
call1, call2 = st.columns(2)
call1.link_button("Call Campus Security · 05 35 86 22 22", "tel:+212535862222",
                  icon=":material/call:", type="primary", width="stretch")
call2.link_button("Health Center nurse · Ext. 2057", "tel:+212535862057", icon=":material/medical_services:",
                  width="stretch")
st.write("")

if helpers.SAFETY_FILE.exists():
    st.markdown(helpers.SAFETY_FILE.read_text(encoding="utf-8"))
else:
    helpers.waiting_for_data(helpers.SAFETY_FILE)
    st.caption("Write campus security's official phone number and the steps to follow in "
               "`data/safety.md` (normal text; Markdown formatting works).")
