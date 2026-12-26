"""What the earlier Streamlit address shows now: this showcase is a website, and each old page links to its new one.

It is deployed on Streamlit Community Cloud from `main`. The website is built from web/ and tools/website/ (see
docs/WEBSITE.md); the app that asks the real assistant code is local_app.py. The last version of the full app is the
tag v1.0.0.
"""
from urllib.parse import urlencode

import streamlit as st

from tools.website.pages import PAGES, SITE, link

st.set_page_config(page_title="Enterprise Agentic Showcase has moved", page_icon=":material/east:")


def moved(page):
    def show() -> None:
        st.title("The showcase has moved")
        st.write("It is now a website that opens at once. Your links still work: this one continues below.")
        st.link_button(f"Open {page.title}", link(page.slug, urlencode(st.query_params.to_dict()), base=SITE), type="primary")
        st.caption(f"New address: {SITE}")
    return show


# One hidden page for every address the app ever had, so that an old link opens the matching page.
st.navigation([st.Page(moved(page), title=page.title, url_path=address, default=not address)
               for page in PAGES for address in (page.slug, *page.old)], position="hidden").run()
