"""Thème (CSS d'après docs/design/), barre latérale et petits composants partagés."""
from datetime import datetime
from html import escape

import streamlit as st

import api_client as api

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
.stApp *:not([data-testid="stIconMaterial"]):not(code):not(pre),
[data-testid="stPopoverBody"] *:not([data-testid="stIconMaterial"]) { font-family: Inter, system-ui, sans-serif; }
[data-testid="stIconMaterial"] { font-family: "Material Symbols Rounded" !important; }
.stApp { background: #F7F8FA; color: #1A1D23; }
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] { display: none; }
.block-container { padding-top: 2.2rem; padding-bottom: 6rem; }

/* Barre latérale */
section[data-testid="stSidebar"] { background: #EEF0F4; border-right: 1px solid #E1E4EA; }
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding-top: 0.5rem; }
section[data-testid="stSidebar"] .stButton button,
section[data-testid="stSidebar"] [data-testid="stPageLink"] a {
  justify-content: flex-start; text-align: left; width: 100%; min-height: 36px; padding: 0 10px;
  border-radius: 8px; border: none; background: transparent; color: #1A1D23; font-size: 14px; font-weight: 400;
}
section[data-testid="stSidebar"] .stButton button > div { justify-content: flex-start; width: 100%; gap: 10px; }
section[data-testid="stSidebar"] .stButton button p { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-align: left; }
section[data-testid="stSidebar"] .stButton button:hover,
section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { background: #E2E5EC; color: #1A1D23; }
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 2px; }
section[data-testid="stSidebar"] [class*="_active"] button { background: #E0E5F5; font-weight: 600; }
section[data-testid="stSidebar"] [data-testid="stPopover"] button { min-height: 36px; width: 34px; padding: 0; justify-content: center; }
section[data-testid="stSidebar"] [data-testid="stPopoverButton"] > div > :last-child { display: none; }

/* Paramètres de l'IA + état : ancrés en bas de la barre latérale */
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { min-height: 100vh; box-sizing: border-box; display: flex; flex-direction: column; }
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div { flex: 1; display: flex; flex-direction: column; }
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"] { flex: 1; }
section[data-testid="stSidebar"] [data-testid="stLayoutWrapper"]:has(> .st-key-side_bottom) {
  margin-top: auto; position: sticky; bottom: 0; background: #EEF0F4; z-index: 1;
}
section[data-testid="stSidebar"] .st-key-side_bottom { border-top: 1px solid #E1E4EA; padding: 8px 0 4px; }

/* Menu « plus d'options » d'une conversation (style shadcn : compact, largeur au contenu) */
[data-testid="stPopoverBody"]:has([class*="st-key-ren_"], [class*="st-key-menu_"]) {
  width: fit-content !important; min-width: 0 !important; max-width: none !important; padding: 4px !important;
  background: #fff; border: 1px solid #E1E4EA; border-radius: 8px; box-shadow: 0 4px 12px rgba(16, 24, 40, 0.10);
}
[data-testid="stPopoverBody"]:has([class*="st-key-ren_"], [class*="st-key-menu_"]) [data-testid="stVerticalBlock"] { gap: 2px; }
[data-testid="stPopoverBody"]:has([class*="st-key-ren_"], [class*="st-key-menu_"]) [data-testid="stElementContainer"],
[data-testid="stPopoverBody"]:has([class*="st-key-ren_"], [class*="st-key-menu_"]) .stButton { width: 100% !important; }
[data-testid="stPopoverBody"]:has([class*="st-key-ren_"], [class*="st-key-menu_"]) .stButton button {
  width: 100%; min-height: 32px; padding: 0 12px 0 8px; justify-content: flex-start; gap: 8px;
  border: none; border-radius: 6px; background: transparent; box-shadow: none; color: #1A1D23; font-size: 14px; font-weight: 400;
}
[data-testid="stPopoverBody"]:has([class*="st-key-ren_"], [class*="st-key-menu_"]) .stButton button > div { justify-content: flex-start; gap: 8px; width: auto; }
[data-testid="stPopoverBody"]:has([class*="st-key-ren_"], [class*="st-key-menu_"]) .stButton button p { white-space: nowrap; }
[data-testid="stPopoverBody"]:has([class*="st-key-ren_"], [class*="st-key-menu_"]) .stButton button:hover { background: #F1F3F5; color: #1A1D23; }
[data-testid="stPopoverBody"]:has([class*="st-key-ren_"], [class*="st-key-menu_"]) :is([class*="st-key-del_"], [class*="st-key-menu_del_"]) button,
[data-testid="stPopoverBody"]:has([class*="st-key-ren_"], [class*="st-key-menu_"]) :is([class*="st-key-del_"], [class*="st-key-menu_del_"]) button:hover { color: #B42318; }
[data-testid="stPopoverBody"]:has([class*="st-key-ren_"], [class*="st-key-menu_"]) :is([class*="st-key-del_"], [class*="st-key-menu_del_"]) button:hover { background: #FDECEA; }
/* Hauteur commune (36 px) des champs et des boutons */
.stButton button, .stFormSubmitButton button, [data-testid="stPopoverButton"], [data-testid="stFileUploader"] button { min-height: 36px; }
[data-testid="stTextInputRootElement"] { height: 36px; min-height: 36px; background: #fff; border: 1px solid #D5D9E1; border-radius: 8px; box-shadow: none; }
[data-testid="stTextInputRootElement"]:focus-within { border-color: #3B5BDB; box-shadow: 0 0 0 3px rgba(59, 91, 219, 0.18); }
[data-testid="stTextInputRootElement"] input { background: transparent !important; height: 34px; padding: 0 12px !important; font-size: 14px; }
[data-testid="stTextInputRootElement"] input::placeholder { color: #8A91A0; opacity: 1; }
[data-baseweb="select"] > div:first-child { min-height: 36px; }

/* Menus déroulants de la base de connaissances : sans chevron */
.st-key-add_menu [data-testid="stPopoverButton"] > div > :last-child,
[class*="st-key-rowmenu_"] [data-testid="stPopoverButton"] > div > :last-child { display: none; }
[class*="st-key-rowmenu_"] [data-testid="stPopoverButton"] { width: 36px; padding: 0; justify-content: center; }
.st-key-add_menu [data-testid="stPopoverButton"], [class*="st-key-rowmenu_"] [data-testid="stPopoverButton"] { border-radius: 8px; font-size: 14px; }

/* Cartes KPI cliquables : un bouton invisible couvre toute la carte */
[class*="st-key-kpicard_"] { position: relative; cursor: pointer; transition: border-color 0.15s, box-shadow 0.15s; }
[class*="st-key-kpicard_"]:hover { border-color: #3B5BDB; box-shadow: 0 1px 4px rgba(16, 24, 40, 0.08); }
[class*="st-key-kpibtn_"] { position: absolute; inset: 0; width: 100% !important; height: 100% !important; }
[class*="st-key-kpibtn_"] .stButton, [class*="st-key-kpibtn_"] [data-testid="stTooltipHoverTarget"] { width: 100%; height: 100%; }
[class*="st-key-kpibtn_"] button { width: 100%; height: 100%; min-height: 100%; opacity: 0; cursor: pointer; }

/* Liste des sources : séparateurs, sans bordure ni marge */
.st-key-source_list { gap: 0 !important; border-top: 1px solid #E1E4EA; }
[class*="st-key-row_"] { gap: 0 !important; padding: 10px 0; border-bottom: 1px solid #E1E4EA; }

[class*="st-key-row_conv_"] { padding: 16px 0; }
[class*="st-key-row_conv_"] [data-testid="stMarkdownContainer"], [class*="st-key-row_conv_"] [data-testid="stMarkdownContainer"] > div { margin: 0 !important; }
[class*="st-key-row_conv_"] .stButton button { justify-content: flex-start; align-items: center; min-height: 24px; height: 24px; padding: 0; text-align: left; }
[class*="st-key-row_conv_"] .stButton button p { font-size: 14px; font-weight: 600; line-height: 24px; margin: 0; }
[class*="st-key-row_conv_"] .stButton button:hover { background: transparent; color: #3B5BDB; }

/* Page Paramètres de l'IA : sections séparées par un trait */
[class*="st-key-setcard_"] { gap: 1rem; }
[data-testid="stForm"] hr, [data-testid="stForm"] [data-testid="stDivider"] { border-color: #E1E4EA; margin: 1.25rem 0; }
[class*="st-key-setcard_"] [data-testid="stWidgetLabel"] p { font-size: 14px; font-weight: 500; }
[class*="st-key-setcard_"] [data-testid="stCaptionContainer"] { margin-top: -0.6rem; }
[class*="st-key-setcard_"] [data-testid="stCaptionContainer"] * { font-size: 13px; color: #5A6170; }
[data-testid="stSelectbox"] [role="group"] { background: #fff !important; border: 1px solid #D5D9E1; border-radius: 8px; min-height: 36px; height: 36px; }
[data-testid="stSelectbox"] [role="group"]:focus-within { border-color: #3B5BDB; box-shadow: 0 0 0 3px rgba(59, 91, 219, 0.18); }
[data-testid="stSelectbox"] input { background: transparent !important; font-size: 14px; }
.st-key-settings_footer { padding-top: 4px; }

/* Pagination (style shadcn) */
.st-key-pager { padding-top: 14px; justify-content: space-between; }
.st-key-pager .pager-info { white-space: nowrap; }
.st-key-pager_nav { gap: 4px !important; }
.st-key-pager_nav button { min-width: 36px; padding: 0 12px; border-radius: 8px; border: 1px solid transparent; background: transparent; color: #1A1D23; font-size: 14px; font-weight: 500; }
.st-key-pager_nav button:hover:not(:disabled) { background: #EEF0F4; }
.st-key-pager_nav button:disabled { opacity: 0.45; }
[class*="st-key-pgactive_"] button { background: #fff !important; border-color: #D5D9E1 !important; box-shadow: 0 1px 2px rgba(16, 24, 40, 0.06); }

/* Onglets (style shadcn) */
[data-testid="stButtonGroup"] [role="radiogroup"] { display: inline-flex; width: fit-content; gap: 2px; padding: 4px; background: #EEF0F4; border-radius: 8px; }
[data-testid="stButtonGroup"] button[data-variant="segmented_control"] {
  min-height: 28px; height: 28px; padding: 0 12px; border: none !important; border-radius: 6px; background: transparent;
  box-shadow: none; color: #5A6170; font-size: 14px; font-weight: 500;
}
[data-testid="stButtonGroup"] button[data-variant="segmented_control"]:hover { color: #1A1D23; }
[data-testid="stButtonGroup"] button[data-variant="segmented_control"][data-selected="true"] {
  background: #fff; color: #1A1D23; box-shadow: 0 1px 2px rgba(16, 24, 40, 0.12);
}

/* Toast (style shadcn) */
[data-testid="stToastContainer"] { top: auto !important; left: auto !important; right: 1.5rem !important; bottom: 1.5rem !important; transform: none; width: max-content; max-width: 90vw; margin: 0 !important; padding: 0 !important; align-items: flex-end; }
[data-testid="stToast"] *:not([data-testid="stToastDynamicIcon"]) { font-family: Inter, system-ui, sans-serif; }
[data-testid="stToast"]:has(.stMarkdownColoredText) [data-testid="stToastDynamicIcon"] { color: #B42318; }
[data-testid="stToast"] {
  background: #fff; color: #1A1D23; border: 1px solid #E1E4EA; border-radius: 8px;
  box-shadow: 0 4px 12px rgba(16, 24, 40, 0.12); padding: 12px 14px; min-width: 280px;
}
[data-testid="stToast"] [data-testid="stToastText"] p { font-size: 14px; font-weight: 500; }
[data-testid="stToast"] [data-testid="stToastDynamicIcon"] { color: #1E7A4F; }

/* Boîte de dialogue (style shadcn) */
[data-testid="stDialog"] { background: rgba(10, 13, 20, 0.5); display: flex !important; align-items: center !important; justify-content: center !important; }
[data-testid="stDialog"] > div { margin: 0 !important; }
[data-testid="stDialog"] *:not([data-testid="stIconMaterial"]) { font-family: Inter, system-ui, sans-serif; }
[data-testid="stDialog"] [role="dialog"] {
  border: 1px solid #E1E4EA; border-radius: 12px; background: #fff; padding: 8px 8px 4px;
  box-shadow: 0 10px 38px rgba(16, 24, 40, 0.22);
}
[data-testid="stDialog"] h2 { font-size: 18px !important; font-weight: 600 !important; letter-spacing: -0.01em; padding: 12px 0 2px 24px !important; }
[data-testid="stDialog"] [data-testid="stCaptionContainer"] { font-size: 14px; margin-bottom: 6px; opacity: 1 !important; }
[data-testid="stDialog"] [data-testid="stCaptionContainer"] * { color: #5A6170 !important; opacity: 1 !important; }
[data-testid="stDialog"] [data-testid="stWidgetLabel"] p { font-size: 14px; font-weight: 500; }
[class*="st-key-"][class*="_footer"] { padding-top: 12px; }
[class*="st-key-"][class*="_footer"] button { min-height: 36px; padding: 0 16px; border-radius: 8px; font-size: 14px; font-weight: 500; box-shadow: none; }
[class*="st-key-"][class*="_footer"] button[kind="secondary"] { background: #fff; border: 1px solid #D5D9E1; color: #1A1D23; }
[class*="st-key-"][class*="_footer"] button[kind="secondary"]:hover { background: #F1F3F5; border-color: #D5D9E1; color: #1A1D23; }
[class*="st-key-"][class*="_footer"] button:disabled { opacity: 0.5; }
[class*="st-key-delete"][class*="_footer"] .stButton button[kind="primary"] { background: #B42318; border-color: #B42318; color: #fff; }
[class*="st-key-delete"][class*="_footer"] .stButton button[kind="primary"]:hover { background: #912018; border-color: #912018; }
[data-testid="stTextAreaRootElement"] { background: #fff; border: 1px solid #D5D9E1; border-radius: 8px; box-shadow: none; }
[data-testid="stTextAreaRootElement"]:focus-within { border-color: #3B5BDB; box-shadow: 0 0 0 3px rgba(59, 91, 219, 0.18); }
textarea { background: transparent !important; font-size: 14px; line-height: 1.5; padding: 10px 12px; }
textarea::placeholder { color: #8A91A0; opacity: 1; }
[data-testid="stDialog"] [data-testid="stFileUploaderDropzone"] { background: #fff; border: 1px dashed #C4CAD4; border-radius: 8px; padding: 16px; }
[data-testid="stDialog"] [data-testid="stFileUploaderDropzone"]:hover { border-color: #3B5BDB; }
[data-testid="stDialog"] [data-testid="stFileUploaderDropzone"] button { border-radius: 8px; border: 1px solid #D5D9E1; background: #fff; font-size: 14px; font-weight: 500; }
[data-testid="stDialog"] [data-testid="stFileUploaderDropzoneInstructions"] { display: none; }
[data-testid="stDialog"] [data-testid="stFileUploaderFile"] { font-size: 14px; }
[data-testid="stDialog"] [data-testid="stAlert"] { border-radius: 8px; font-size: 14px; }
[data-testid="stDialog"] > div:has(.st-key-chunks_list), [data-testid="stDialog"] [role="dialog"]:has(.st-key-chunks_list) { width: 720px !important; max-width: 92vw !important; }
.st-key-chunks_list { max-height: 380px; overflow-y: auto; padding: 0 4px 16px 0; }
html:has([data-testid="stDialog"]) [data-testid="stPopoverBody"] { display: none !important; }
.chunk-label { font-size: 12px; font-weight: 600; color: #5A6170; margin: 10px 0 6px; }
.chunk-label:first-child { margin-top: 0; }
.brand { padding: 4px 10px 16px; font-weight: 700; font-size: 18px; }
.side-label { padding: 18px 10px 10px; line-height: 1.2; font-size: 12px; font-weight: 600; color: #5A6170; }
.status { display: flex; align-items: center; gap: 8px; padding: 6px 10px; font-size: 12px; color: #5A6170; }
.dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }

/* Boutons */
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] { background: #3B5BDB; border-color: #3B5BDB; border-radius: 8px; font-weight: 600; }
.stButton button[kind="primary"]:hover { background: #2B46B0; border-color: #2B46B0; }
.stButton button[kind="secondary"] { border-radius: 8px; border-color: #D5D9E1; }

/* Chat */
.user-row { display: flex; justify-content: flex-end; margin: 18px 0 10px; }
.user-bubble { max-width: 80%; background: #E6E9F0; border-radius: 16px; padding: 10px 16px; font-size: 15px; line-height: 1.55; white-space: pre-wrap; }
.not-found { background: #FFF7EF; border: 1px solid #F3D2B3; color: #8A3B00; border-radius: 12px; padding: 12px 16px; font-size: 14px; margin: 4px 0; }
.meta { font-size: 12px; color: #5A6170; margin: 2px 0 6px; }
.cite { display: inline-flex; align-items: center; justify-content: center; min-width: 20px; height: 20px; padding: 0 6px;
  border-radius: 999px; background: #E0E5F5; color: #2B46B0; font-size: 12px; font-weight: 600; margin: 0 2px; }
[data-testid="stPopover"] button { border-radius: 999px; font-size: 13px; }
.extract { background: #F7F8FA; border-left: 3px solid #3B5BDB; padding: 10px 14px; border-radius: 0 6px 6px 0; font-size: 14px; line-height: 1.55; white-space: pre-wrap; }

/* Cartes et pastilles */
.card { background: #fff; border: 1px solid #E1E4EA; border-radius: 12px; padding: 16px 18px; }
.card-title { font-weight: 600; font-size: 15px; }
.card-count { font-size: 26px; font-weight: 700; margin: 4px 0; }
.muted { color: #5A6170; font-size: 13px; }
.pill { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }
.pill-indexed { background: #E3F4EB; color: #1E7A4F; }
.pill-indexing, .pill-pending { background: #E0E5F5; color: #2B46B0; }
.pill-error { background: #FDECEA; color: #B42318; }
.pill-gap { background: #FDE9D7; color: #8A3B00; }
[data-testid="stHeading"] h1 { font-size: 28px !important; font-weight: 600 !important; letter-spacing: -0.01em; padding-bottom: 4px; }
[data-testid="stSidebarHeader"], [data-testid="stSidebarCollapseButton"], [data-testid="stExpandSidebarButton"] { display: none; }
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding-top: 1.25rem; }
[data-testid="stForm"] { border: none; padding: 0; }
</style>
"""

STATUS_LABELS = {"indexed": "Indexée", "indexing": "Indexation…", "pending": "En attente", "error": "Erreur"}
TYPE_LABELS = {"file": "Fichier", "richtext": "Texte riche", "faq": "FAQ"}


def flash(message: str, error: bool = False) -> None:
    """Message à afficher en toast au prochain rendu (survit au st.rerun())."""
    st.session_state["flash"] = (message, error)


def setup(max_width: int = 820) -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    if "flash" in st.session_state:
        message, error = st.session_state.pop("flash")
        st.toast(f":red[{message}]" if error else message, icon=":material/error:" if error else ":material/check_circle:")
    st.markdown(
        f"<style>.block-container, [data-testid='stBottomBlockContainer'] {{ max-width: {max_width}px; }}</style>",
        unsafe_allow_html=True,
    )


def go(page: str, **state) -> None:
    for key, value in state.items():
        st.session_state[key] = value
    query = {"c": str(state["conversation_id"])} if state.get("conversation_id") else None
    st.switch_page(page, query_params=query)


def open_conversation(conversation_id: int | None) -> None:
    st.session_state["conversation_id"] = conversation_id


@st.dialog("Renommer la conversation", width="small", position="center")
def rename_dialog(conversation: dict) -> None:
    st.caption("Donnez un titre court pour retrouver cette conversation plus facilement.")
    title = st.text_input("Titre", value=conversation["title"], max_chars=120, placeholder="Ex. : Congés et RTT")
    error = st.empty()
    with st.container(key="rename_footer", horizontal=True, horizontal_alignment="right", gap="small"):
        if st.button("Annuler", key="rename_cancel"):
            st.rerun()
        if st.button("Enregistrer", key="rename_save", type="primary"):
            if not title.strip():
                error.error("Le titre ne peut pas être vide.")
                return
            try:
                api.rename_conversation(conversation["id"], title.strip())
                flash("Conversation renommée.")
            except api.ApiError as exc:
                flash(f"Impossible de renommer la conversation : {exc}", error=True)
            st.rerun()


@st.dialog("Supprimer la conversation", width="small", position="center")
def delete_dialog(conversation: dict) -> None:
    st.caption(f"« {conversation['title']} » et tous ses messages seront définitivement supprimés. Cette action est irréversible.")
    with st.container(key="delete_footer", horizontal=True, horizontal_alignment="right", gap="small"):
        if st.button("Annuler", key="delete_cancel"):
            st.rerun()
        if st.button("Supprimer", key="delete_confirm", type="primary"):
            try:
                api.delete_conversation(conversation["id"])
                if st.session_state.get("conversation_id") == conversation["id"]:
                    st.session_state["conversation_id"] = None
                flash("Conversation supprimée.")
            except api.ApiError as exc:
                flash(f"Impossible de supprimer la conversation : {exc}", error=True)
            st.rerun()


def _nav_button(name, label, icon, page, state, active) -> None:
    with st.container(key=f"nav_{name}_{'active' if name == active else 'idle'}"):
        if st.button(label, icon=icon, key=f"nav_{name}", width="stretch", type="tertiary"):
            go(page, **state)


def sidebar(active: str | None = None) -> None:
    """Navigation complète, façon assistant IA (D-011)."""
    with st.sidebar:
        st.markdown('<div class="brand">Assistant RAG</div>', unsafe_allow_html=True)
        try:
            open_gaps = len(api.list_gaps(resolved=False))
        except api.ApiError:
            open_gaps = 0
        nav_items = [
            ("chat", "Nouvelle conversation", ":material/add:", "views/chat.py", {"conversation_id": None}),
            ("search", "Rechercher", ":material/search:", "views/search.py", {}),
            ("knowledge", "Base de connaissances", ":material/menu_book:", "views/knowledge.py", {}),
            ("gaps", f"Questions sans réponse ({open_gaps})" if open_gaps else "Questions sans réponse",
             ":material/help:", "views/gaps.py", {}),
        ]
        for name, label, icon, page, state in nav_items:
            _nav_button(name, label, icon, page, state, active)

        st.markdown('<div class="side-label">Récentes</div>', unsafe_allow_html=True)
        try:
            conversations = api.list_conversations(limit=15)
        except api.ApiError:
            conversations = []
        if not conversations:
            st.markdown('<div class="muted" style="padding:0 10px">Aucune conversation</div>', unsafe_allow_html=True)
        current = st.session_state.get("conversation_id") if active == "conversation" else None
        for conv in conversations:
            left, right = st.columns([6, 1], gap=None, vertical_alignment="center")
            with left:
                state = "active" if conv["id"] == current else "idle"
                with st.container(key=f"recent_{conv['id']}_{state}"):
                    if st.button(conv["title"], key=f"conv_{conv['id']}", width="stretch", type="tertiary"):
                        go("views/chat.py", conversation_id=conv["id"])
            with right:
                with st.popover("", icon=":material/more_horiz:", type="tertiary"):
                    if st.button("Renommer", key=f"ren_{conv['id']}", icon=":material/edit:"):
                        rename_dialog(conv)
                    if st.button("Supprimer", key=f"del_{conv['id']}", icon=":material/delete:"):
                        delete_dialog(conv)

        with st.container(key="side_bottom"):
            _nav_button("settings", "Paramètres de l'IA", ":material/tune:", "views/settings.py", {}, active)
            st.markdown(status_html(api.get_health()), unsafe_allow_html=True)


def status_html(health: dict | None) -> str:
    if health is None:
        color, text = "#B42318", "API injoignable"
    elif not health["ollama"]["ok"]:
        color, text = "#B42318", "Ollama non lancé"
    elif health["ollama"].get("missing"):
        color, text = "#B8860B", "Modèle manquant : " + ", ".join(health["ollama"]["missing"])
    else:
        try:
            model = api.get_settings()["llm_model"]
        except api.ApiError:
            model = ""
        color, text = "#1E8E5A", f"Ollama connecté · {model}"
    return f'<div class="status"><span class="dot" style="background:{color}"></span>{escape(text)}</div>'


def pill(status: str) -> str:
    return f'<span class="pill pill-{status}">{STATUS_LABELS.get(status, status)}</span>'


def fmt_date(iso: str) -> str:
    try:
        value = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone()
    except ValueError:
        return iso
    today = datetime.now().astimezone().date()
    if value.date() == today:
        return f"Aujourd'hui, {value:%H:%M}"
    return f"{value:%d/%m/%Y, %H:%M}"


def guard(fn):
    """Affiche une erreur propre si l'API ne répond pas."""
    try:
        return fn()
    except api.ApiError as exc:
        st.error(str(exc))
        st.stop()
