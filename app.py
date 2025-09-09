import streamlit as st

from giv.pages import PAGES


def init_session_state() -> None:
    if "selected_page" not in st.session_state:
        st.session_state.selected_page = list(PAGES.keys())[0]
    if "_last_page" not in st.session_state:
        st.session_state._last_page = st.session_state.selected_page


def render_sidebar() -> None:
    st.sidebar.title("GIV — Global Inequality Visualizer")
    st.sidebar.caption("Explore, simulate, and forecast inequality drivers.")
    selected = st.sidebar.radio(
        "Navigate",
        list(PAGES.keys()),
        index=list(PAGES.keys()).index(st.session_state.selected_page),
        label_visibility="collapsed",
    )
    if selected != st.session_state.selected_page:
        st.session_state._last_page = st.session_state.selected_page
        st.session_state.selected_page = selected
        # Inject scroll-to-top
        st.markdown("""
        <script>
          window.setTimeout(() => { window.scrollTo({top: 0, behavior: 'smooth'}); }, 50);
        </script>
        """, unsafe_allow_html=True)
    st.sidebar.markdown("---")
    st.sidebar.write("Data: World Bank, IMF, UNDP, WHO (sampled)")
    st.sidebar.write("Tech: Streamlit, Pandas, Plotly")


def main() -> None:
    st.set_page_config(page_title="GIV — Global Inequality Visualizer", layout="wide", page_icon="assets/logo.svg")
    # Inject custom styles
    with open("assets/styles.css", "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    init_session_state()
    render_sidebar()

    # Header
    col_logo, col_title, col_badge = st.columns([0.08, 0.62, 0.3])
    with col_logo:
        st.image("assets/logo.svg")
    with col_title:
        st.markdown(
            """
            <div class="giv-header">
              <div class="title">Global Inequality Visualizer</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_badge:
        st.markdown("<div style='text-align:right'><span class='giv-badge'>v0.1 • Preview</span></div>", unsafe_allow_html=True)

    page_title, render_fn = PAGES[st.session_state.selected_page]
    st.markdown(f"<div class='giv-card'><h3>{page_title}</h3>", unsafe_allow_html=True)
    render_fn()
    st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()


