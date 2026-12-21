"""Questions sans réponse : à compléter dans la base."""
from html import escape

import streamlit as st

import api_client as api
import ui

ui.setup(max_width=1000)
ui.sidebar(active="gaps")

st.title("Questions sans réponse")
st.markdown(
    "<p class='muted' style='margin-top:6px'>Les questions pour lesquelles l'assistant n'a trouvé aucun extrait assez "
    "pertinent. Complétez la base pour qu'il sache y répondre.</p>",
    unsafe_allow_html=True,
)


@st.dialog("Ajouter à la FAQ", width="medium", position="center")
def to_faq(gap: dict) -> None:
    st.caption("Rédigez la réponse : la question sera ajoutée à la FAQ puis marquée comme traitée.")
    question = st.text_input("Question", value=gap["question"], placeholder="Ex. : Comment réserver une salle de réunion ?")
    answer = st.text_area("Réponse", height=160, placeholder="Ex. : Réservez la salle depuis l'agenda partagé, au moins 24 h à l'avance.")
    error = st.empty()
    with st.container(key="gapfaq_footer", horizontal=True, horizontal_alignment="right", gap="small"):
        if st.button("Annuler", key="gapfaq_cancel"):
            st.rerun()
        if st.button("Ajouter", key="gapfaq_save", type="primary"):
            if not (question.strip() and answer.strip()):
                error.error("Renseignez la question et la réponse.")
                return
            try:
                api.add_faq(question, answer)
                api.set_gap_resolved(gap["id"], True)
            except api.ApiError as exc:
                error.error(str(exc))
                return
            ui.flash("Question ajoutée à la FAQ et marquée comme traitée.")
            st.rerun()


def set_resolved(gap: dict, resolved: bool) -> None:
    try:
        api.set_gap_resolved(gap["id"], resolved)
        ui.flash("Question marquée comme traitée." if resolved else "Question rouverte.")
    except api.ApiError as exc:
        ui.flash(f"Impossible de modifier la question : {exc}", error=True)
    st.rerun()


todo = ui.guard(lambda: api.list_gaps(resolved=False))
done = ui.guard(lambda: api.list_gaps(resolved=True))
labels = {"todo": f"À traiter ({len(todo)})", "done": f"Traitées ({len(done)})"}
choice = st.segmented_control("Statut", list(labels), default="todo", format_func=labels.get, label_visibility="collapsed") or "todo"
gaps = todo if choice == "todo" else done

st.markdown(
    f"<div class='muted' style='margin:6px 0'>{len(gaps)} question{'s' if len(gaps) > 1 else ''}</div>",
    unsafe_allow_html=True,
)
if not gaps:
    message = (
        "Rien à traiter : l'assistant a trouvé une réponse à toutes les questions."
        if choice == "todo" else "Aucune question traitée pour l'instant."
    )
    st.markdown(f"<div class='card muted'>{message}</div>", unsafe_allow_html=True)

with st.container(key="source_list"):
    for gap in gaps:
        with st.container(key=f"row_gap_{gap['id']}"):
            text, actions = st.columns([4, 2], vertical_alignment="center")
            meta = ui.fmt_date(gap["created_at"])
            if gap.get("best_score") is not None:
                meta += f" · meilleur score {gap['best_score']:.2f}".replace(".", ",")
            text.markdown(f"**{escape(gap['question'])}**<br><span class='muted'>{meta}</span>", unsafe_allow_html=True)
            with actions.container(horizontal=True, horizontal_alignment="right", gap="small"):
                if choice == "todo" and st.button("Ajouter à la FAQ", key=f"faq_{gap['id']}", type="primary"):
                    to_faq(gap)
                with st.popover("", icon=":material/more_horiz:", type="tertiary", key=f"rowmenu_gap_{gap['id']}"):
                    if gap.get("conversation_id") and st.button("Voir la conversation", key=f"menu_conv_{gap['id']}", icon=":material/chat:"):
                        ui.go("views/chat.py", conversation_id=gap["conversation_id"])
                    if choice == "todo":
                        if st.button("Marquer comme traitée", key=f"menu_ok_{gap['id']}", icon=":material/check:"):
                            set_resolved(gap, True)
                    elif st.button("Rouvrir", key=f"menu_open_{gap['id']}", icon=":material/undo:"):
                        set_resolved(gap, False)
