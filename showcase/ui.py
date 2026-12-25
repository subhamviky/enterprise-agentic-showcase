import streamlit as st

from showcase.content import DOCS_URL, GLOSSARY, PORTFOLIO_URL, PROFILE_URL
from showcase.store import recording

BADGES = {"explore": ":blue-badge[Explore · static]", "replay": ":orange-badge[Replay · recorded output]",
          "live": ":green-badge[Live · local]"}


def header(title: str, mode: str, source: str | None = None, intro: str | None = None) -> None:
    st.title(title)
    line = BADGES[mode]
    if source:
        rec = recording(source)
        line += f" recorded {rec['recorded_at']} · {rec['source']}"
    st.markdown(line)
    if intro:
        st.write(intro)


def sidebar_help() -> None:
    with st.sidebar:
        with st.expander("Plain-English glossary"):
            for term, text in GLOSSARY.items():
                st.markdown(f"**{term}**: {text}")
        st.caption("All data is synthetic. Nothing here writes to a database or calls a cloud service.")
        st.markdown(f"**Built by Subham Gupta**  \n[E2A Framework Docs]({DOCS_URL}) · [Engineering portfolio]({PORTFOLIO_URL}) · [GitHub profile]({PROFILE_URL})")
