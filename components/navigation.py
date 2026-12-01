import streamlit as st

from auth import session


def render_header():
    col1, col2 = st.columns([4, 1])
    with col1:
        st.markdown(
            "### 🏥 Tech.Care &nbsp;·&nbsp; Patient Dashboard",
            help="Synthetic demo data only - not for real clinical use.",
        )
    with col2:
        user = session.current_user()
        if user:
            st.caption(f"{user['name']} ({session.current_role()})")
            if st.button("Log out", key="logout_button", use_container_width=True):
                session.logout()
                st.rerun()
    st.divider()
