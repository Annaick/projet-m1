"""Paramètres de l'IA : personnalité, modèle, recherche dans la base."""
import streamlit as st

import api_client as api
import ui

ui.setup(max_width=1000)
ui.sidebar(active="settings")

TONES = ["professionnel", "neutre", "chaleureux", "concis"]

st.title("Paramètres de l'IA")
st.markdown(
    "<p class='muted' style='margin-top:6px'>Comment l'assistant se comporte, quel modèle il utilise et comment il cherche dans la base.</p>",
    unsafe_allow_html=True,
)

current = ui.guard(api.get_settings)
health = api.get_health() or {}
installed = [m for m in health.get("ollama", {}).get("models", []) if "embed" not in m]
models = sorted(set(installed) | {current["llm_model"]})


def card_header(title: str, description: str) -> None:
    st.markdown(f"<div class='card-title'>{title}</div><div class='muted' style='margin-bottom:14px'>{description}</div>", unsafe_allow_html=True)


with st.form("settings", border=False):
    with st.container(key="setcard_personality"):
        card_header("Personnalité", "Le ton et les règles que l'assistant suit dans chaque réponse.")
        tone = st.segmented_control(
            "Ton", TONES, default=current["tone"] if current["tone"] in TONES else None, format_func=str.capitalize
        )
        directives = st.text_area(
            "Directives générales", value=current["directives"], height=110,
            placeholder="Ex. : Réponds en français, de façon concise.",
        )
        st.caption("Règles ajoutées à chaque réponse, une par ligne.")
        system_prompt = st.text_area("Prompt système", value=current["system_prompt"], height=170)
        st.caption("Les extraits numérotés et la question sont ajoutés automatiquement après ce texte.")

    st.divider()
    with st.container(key="setcard_model"):
        card_header("Modèle", "Le modèle de langage qui rédige les réponses.")
        llm_model = st.selectbox("Modèle de langage", models, index=models.index(current["llm_model"]))
        st.caption("Modèles installés dans Ollama.")
        temperature = st.slider("Température", 0.0, 1.0, float(current["temperature"]), 0.05)
        st.caption("Bas : réponses fidèles et stables. Haut : plus créatif, avec plus de risque d'invention.")

    st.divider()
    with st.container(key="setcard_search"):
        card_header("Recherche dans la base", "Comment l'assistant retrouve les extraits utiles.")
        top_k = st.slider("Nombre d'extraits utilisés (top-k)", 1, 10, int(current["top_k"]))
        st.caption("Les extraits les plus proches transmis au modèle.")
        threshold = st.slider("Seuil de pertinence", 0.0, 1.0, float(current["score_threshold"]), 0.01)
        st.caption("Sous ce score, l'extrait est ignoré. Si aucun ne passe, l'assistant répond qu'il ne sait pas.")

    st.divider()
    with st.container(key="settings_footer", horizontal=True, horizontal_alignment="right", gap="small"):
        reset = st.form_submit_button("Rétablir le prompt par défaut")
        save = st.form_submit_button("Enregistrer", type="primary")

if save or reset:
    body = {
        "system_prompt": api.default_prompt() if reset else system_prompt,
        "tone": tone or "",
        "directives": directives,
        "llm_model": llm_model,
        "temperature": temperature,
        "top_k": top_k,
        "score_threshold": threshold,
    }
    try:
        api.put_settings(body)
    except api.ApiError as exc:
        ui.flash(f"Impossible d'enregistrer les paramètres : {exc}", error=True)
    else:
        ui.flash("Prompt système rétabli par défaut." if reset else "Paramètres enregistrés.")
    st.rerun()
