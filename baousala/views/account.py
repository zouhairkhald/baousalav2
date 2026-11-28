# views/account.py
# Change password (for a signed-in student). Simple page for now: it will move into the profile page later.
# The logic is in accounts.change_password(); this file is only the form.

import streamlit as st

import accounts
import ui

account = st.session_state.account
ui.page_header("Your account", "Change password",
               "Choose a new password. You stay signed in here; your other browsers and devices are signed out.")

left, middle, right = st.columns([1, 2, 1])
with middle:
    if st.session_state.pop("password_changed", False):
        st.success("Your password was changed. Your other browsers and devices were signed out.")
    # A new form key after a successful change empties the boxes (on a mistake, they keep what you typed)
    with st.form(f"change_password_{st.session_state.get('password_form', 0)}"):
        current = st.text_input("Current password", type="password")
        new = st.text_input("New password", type="password")
        new2 = st.text_input("Repeat the new password", type="password")
        ui.password_meter("New password")
        if st.form_submit_button("Change my password", type="primary", width="stretch"):
            error = accounts.change_password(account["email"], current, new, new2,
                                             keep_session=st.session_state.get("session_code"))
            if error:
                st.error(error)
            else:
                st.session_state.password_changed = True
                st.session_state.password_form = st.session_state.get("password_form", 0) + 1
                st.rerun()
