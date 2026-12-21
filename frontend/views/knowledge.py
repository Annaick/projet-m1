"""Base de connaissances : fichiers, texte riche, FAQ (inspirée de GoHighLevel)."""
from html import escape

import streamlit as st

import api_client as api
import ui

ui.setup(max_width=1000)
ui.sidebar(active="knowledge")


# --- Dialogues (style shadcn : titre, description, champs, pied de page à droite) -------------

def _footer(key: str):
    return st.container(key=key, horizontal=True, horizontal_alignment="right", gap="small")


@st.dialog("Ajouter des fichiers", width="medium", position="center")
def add_files() -> None:
    st.caption("Formats acceptés : PDF, TXT, MD et DOCX, 20 Mo maximum par fichier.")
    files = st.file_uploader("Fichiers", type=["pdf", "txt", "md", "docx"], accept_multiple_files=True)
    error = st.empty()
    with _footer("files_footer"):
        if st.button("Annuler", key="files_cancel"):
            st.rerun()
        if st.button("Ajouter", key="files_save", type="primary", disabled=not files):
            try:
                api.upload_files([(f.name, f.getvalue(), f.type or "application/octet-stream") for f in files])
            except api.ApiError as exc:
                error.error(str(exc))
                return
            ui.flash(f"{len(files)} fichier{'s' if len(files) > 1 else ''} ajouté{'s' if len(files) > 1 else ''}, indexation en cours.")
            st.rerun()


def _richtext_form(source: dict | None) -> None:
    st.caption("Saisissez un texte que l'assistant pourra citer. Le Markdown est accepté : titres, listes, gras.")
    title = st.text_input("Titre", value=source["title"] if source else "", placeholder="Ex. : Politique de télétravail")
    content = st.text_area(
        "Contenu", value=source["content"] if source else "", height=240,
        placeholder="Ex. : Le télétravail est possible jusqu'à 3 jours par semaine…",
    )
    error = st.empty()
    with _footer("richtext_footer"):
        if st.button("Annuler", key="richtext_cancel"):
            st.rerun()
        if st.button("Enregistrer" if source else "Ajouter", key="richtext_save", type="primary"):
            if not (title.strip() and content.strip()):
                error.error("Renseignez le titre et le contenu.")
                return
            try:
                if source:
                    api.update_source(source["id"], {"title": title, "content": content})
                else:
                    api.add_richtext(title, content)
            except api.ApiError as exc:
                error.error(str(exc))
                return
            ui.flash("Texte modifié." if source else "Texte ajouté, indexation en cours.")
            st.rerun()


def add_richtext(source: dict | None = None) -> None:
    st.dialog("Modifier le texte" if source else "Ajouter un texte", width="medium", position="center")(_richtext_form)(source)


def _faq_form(source: dict | None) -> None:
    st.caption("Une question fréquente et sa réponse. L'assistant s'appuiera dessus pour répondre.")
    question = st.text_input("Question", value=source["question"] if source else "",
                             placeholder="Ex. : Comment réserver une salle de réunion ?")
    answer = st.text_area("Réponse", value=source["answer"] if source else "", height=160,
                          placeholder="Ex. : Réservez la salle depuis l'agenda partagé, au moins 24 h à l'avance.")
    error = st.empty()
    with _footer("faq_footer"):
        if st.button("Annuler", key="faq_cancel"):
            st.rerun()
        if st.button("Enregistrer" if source else "Ajouter", key="faq_save", type="primary"):
            if not (question.strip() and answer.strip()):
                error.error("Renseignez la question et la réponse.")
                return
            try:
                if source:
                    api.update_source(source["id"], {"question": question, "answer": answer})
                else:
                    api.add_faq(question, answer)
            except api.ApiError as exc:
                error.error(str(exc))
                return
            ui.flash("Question modifiée." if source else "Question ajoutée, indexation en cours.")
            st.rerun()


def add_faq(source: dict | None = None) -> None:
    st.dialog("Modifier la question" if source else "Ajouter une question", width="medium", position="center")(_faq_form)(source)


@st.dialog("Contenu indexé", width="small", position="center")
def show_chunks(source: dict) -> None:
    chunks = api.source_chunks(source["id"])
    st.caption(f"{source['title']} · {ui.TYPE_LABELS[source['type']]} · {len(chunks)} fragment{'s' if len(chunks) > 1 else ''}")
    if not chunks:
        st.markdown("<div class='muted' style='padding:8px 0'>Aucun fragment indexé.</div>", unsafe_allow_html=True)
    with st.container(key="chunks_list"):
        for c in chunks:
            page = f" · page {c['page']}" if c["page"] else ""
            st.markdown(
                f"<div class='chunk-label'>Fragment {c['position'] + 1}{page}</div>"
                f"<div class='extract'>{escape(c['text'])}</div>",
                unsafe_allow_html=True,
            )


@st.dialog("Supprimer la source", width="small", position="center")
def delete_source(source: dict) -> None:
    st.caption(f"« {source['title']} » et ses fragments indexés seront définitivement supprimés. Cette action est irréversible.")
    with _footer("delete_source_footer"):
        if st.button("Annuler", key="delete_source_cancel"):
            st.rerun()
        if st.button("Supprimer", key="delete_source_confirm", type="primary"):
            try:
                api.delete_source(source["id"])
                ui.flash("Source supprimée.")
            except api.ApiError as exc:
                ui.flash(f"Impossible de supprimer la source : {exc}", error=True)
            st.rerun()


# --- Page ---------------------------------------------------------------------------------

head, action = st.columns([4, 1], vertical_alignment="bottom")
head.title("Base de connaissances")
head.markdown(
    "<p class='muted' style='margin-top:6px'>Les documents que l'assistant utilise pour répondre. "
    "Tout ajout est découpé, vectorisé et indexé automatiquement.</p>",
    unsafe_allow_html=True,
)
with action.container(horizontal=True, horizontal_alignment="right"):
    with st.popover("Ajouter", icon=":material/add:", type="primary", width="content", key="add_menu"):
        if st.button("Fichiers", key="menu_add_files", icon=":material/upload_file:"):
            add_files()
        if st.button("Texte riche", key="menu_add_text", icon=":material/article:"):
            add_richtext()
        if st.button("Question / réponse", key="menu_add_faq", icon=":material/quiz:"):
            add_faq()

summary = ui.guard(api.knowledge_summary)
cards = [
    ("file", "Fichiers", "PDF, TXT, MD, DOCX", add_files),
    ("richtext", "Texte riche", "Textes saisis dans l'application", add_richtext),
    ("faq", "FAQ", "Paires question / réponse", add_faq),
]
for col, (type_, label, hint, opener) in zip(st.columns(3), cards):
    with col.container(border=True, key=f"kpicard_{type_}"):
        st.markdown(f"<div class='card-title'>{label}</div><div class='muted'>{hint}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='card-count'>{summary['by_type'][type_]}</div>", unsafe_allow_html=True)
        if st.button(label, key=f"kpibtn_{type_}"):
            opener()

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
filter_col, search_col = st.columns([3, 2], vertical_alignment="center")
choice = filter_col.segmented_control(
    "Type", ["Tout", "Fichiers", "Texte riche", "FAQ"], default="Tout", label_visibility="collapsed"
)
query = search_col.text_input("Filtrer", placeholder="Filtrer les sources", label_visibility="collapsed")
type_filter = {"Fichiers": "file", "Texte riche": "richtext", "FAQ": "faq"}.get(choice or "Tout")


PAGE_SIZE = 10


def go_to_page(page: int) -> None:
    st.session_state["src_page"] = page


def pager(page: int, pages: int, total: int) -> None:
    first, last = page * PAGE_SIZE + 1, min((page + 1) * PAGE_SIZE, total)
    start = max(0, min(page - 2, pages - 5))
    numbers = range(start, min(pages, start + 5))
    with st.container(key="pager", horizontal=True, vertical_alignment="center"):
        st.markdown(f"<div class='muted pager-info'>{first}–{last} sur {total}</div>", unsafe_allow_html=True)
        with st.container(key="pager_nav", horizontal=True, horizontal_alignment="right", gap="small"):
            st.button("Précédent", key="pg_prev", icon=":material/chevron_left:", type="tertiary",
                      disabled=page == 0, on_click=go_to_page, args=(page - 1,))
            for n in numbers:
                st.button(str(n + 1), key=f"pgactive_{n}" if n == page else f"pg_{n}", type="tertiary",
                          on_click=go_to_page, args=(n,))
            st.button("Suivant", key="pg_next", icon=":material/chevron_right:", icon_position="right", type="tertiary",
                      disabled=page >= pages - 1, on_click=go_to_page, args=(page + 1,))


@st.fragment(run_every=None)
def source_table() -> None:
    sources = ui.guard(lambda: api.list_sources(type_filter, query.strip() or None))
    busy = any(s["status"] in ("pending", "indexing") for s in sources)
    filters = (type_filter, query.strip())
    if st.session_state.get("src_filters") != filters:
        st.session_state["src_filters"] = filters
        st.session_state["src_page"] = 0
    pages = max(1, -(-len(sources) // PAGE_SIZE))
    page = min(st.session_state.get("src_page", 0), pages - 1)
    st.session_state["src_page"] = page
    total = len(sources)
    sources = sources[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]
    st.markdown(
        f"<div class='muted' style='margin:6px 0'>{total} source{'s' if total > 1 else ''}"
        f"{' · indexation en cours, actualisation automatique' if busy else ''}</div>",
        unsafe_allow_html=True,
    )
    if not sources:
        st.markdown("<div class='card muted'>Aucune source pour l'instant.</div>", unsafe_allow_html=True)
    with st.container(key="source_list"):
        for s in sources:
            with st.container(key=f"row_{s['id']}"):
                name, type_col, frag, state, date, menu = st.columns([4, 1.4, 1, 1.6, 1.8, 0.6], vertical_alignment="center")
                name.markdown(f"**{escape(s['title'])}**")
                type_col.markdown(f"<span class='muted'>{ui.TYPE_LABELS[s['type']]}</span>", unsafe_allow_html=True)
                frag.markdown(f"<span class='muted'>{s['chunks'] or '—'}</span>", unsafe_allow_html=True)
                state.markdown(ui.pill(s["status"]), unsafe_allow_html=True)
                date.markdown(f"<span class='muted'>{ui.fmt_date(s['created_at'])}</span>", unsafe_allow_html=True)
                with menu.popover("", icon=":material/more_horiz:", type="tertiary", key=f"rowmenu_{s['id']}"):
                    if st.button("Voir le contenu indexé", key=f"menu_see_{s['id']}", icon=":material/visibility:"):
                        show_chunks(s)
                    if s["type"] != "file" and st.button("Modifier", key=f"menu_edit_{s['id']}", icon=":material/edit:"):
                        full = api.get_source(s["id"])
                        (add_faq if s["type"] == "faq" else add_richtext)(full)
                    if st.button("Réindexer", key=f"menu_re_{s['id']}", icon=":material/refresh:"):
                        try:
                            api.reindex_source(s["id"])
                            ui.flash("Réindexation lancée.")
                        except api.ApiError as exc:
                            ui.flash(f"Impossible de réindexer la source : {exc}", error=True)
                        st.rerun()
                    if st.button("Supprimer", key=f"menu_del_{s['id']}", icon=":material/delete:"):
                        delete_source(s)
                if s["status"] == "error" and s["error"]:
                    st.markdown(f"<div style='color:#B42318;font-size:13px'>{escape(s['error'])}</div>", unsafe_allow_html=True)
    if pages > 1:
        pager(page, pages, total)
    if busy:
        import time

        time.sleep(2)
        st.rerun(scope="fragment")


source_table()
