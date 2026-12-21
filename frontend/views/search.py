"""Recherche dans les conversations (titre et contenu des messages)."""
from html import escape

import streamlit as st

import api_client as api
import ui

ui.setup(max_width=1000)
ui.sidebar(active="search")

st.title("Rechercher")
st.markdown(
    "<p class='muted' style='margin-top:6px'>Retrouvez une conversation par mot-clé, dans son titre ou dans ses messages.</p>",
    unsafe_allow_html=True,
)
query = st.text_input("Rechercher", placeholder="Mot-clé dans un titre ou un message…", label_visibility="collapsed")
results = ui.guard(lambda: api.list_conversations(q=query.strip() or None, limit=100))

st.markdown(
    f"<div class='muted' style='margin:6px 0'>{len(results)} conversation{'s' if len(results) > 1 else ''}</div>",
    unsafe_allow_html=True,
)
if not results:
    message = "Aucune conversation ne correspond." if query.strip() else "Aucune conversation pour l'instant."
    st.markdown(f"<div class='card muted'>{message}</div>", unsafe_allow_html=True)
with st.container(key="source_list"):
    for conv in results:
        with st.container(key=f"row_conv_{conv['id']}"):
            title, date = st.columns([4, 1.4], vertical_alignment="center")
            if title.button(conv["title"], key=f"s_{conv['id']}", type="tertiary"):
                ui.go("views/chat.py", conversation_id=conv["id"])
            date.markdown(f"<div class='muted' style='text-align:right'>{escape(ui.fmt_date(conv['updated_at']))}</div>", unsafe_allow_html=True)
