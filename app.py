import copy

import streamlit as st

from config.settings import DEFAULT_MODEL

from src.pipeline import analyze_meeting

from exporters.report_exporter import (
    export_pdf,
    export_txt
)


# ==================================================
# 1. CONFIGURATION DE L'APPLICATION
# ==================================================

st.set_page_config(
    page_title="MeetInsight AI",
    page_icon="📝",
    layout="wide"
)


# ==================================================
# 2. PERSONNALISATION CSS
# ==================================================

st.markdown("""
<style>

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(
        120deg, #101e35, #254b87
    );
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 24px;
    color: white;
}

.hero h1 {
    color: white;
    font-size: 36px;
    margin: 0;
    padding: 0;
}

.hero p {
    color: #dbeafe;
    font-size: 16px;
    margin-top: 12px;
    margin-bottom: 0;
}

[data-testid="stMetric"] {
    border: 1px solid rgba(128,128,128,0.22);
    border-radius: 14px;
    padding: 18px;
}

.stButton > button,
.stDownloadButton > button {
    border-radius: 10px;
    min-height: 44px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. GESTION DE LA SESSION
# ==================================================

if "report" not in st.session_state:

    st.session_state.report = None

if "report_version" not in st.session_state:

    st.session_state.report_version = 0


# ==================================================
# 4. BARRE LATERALE
# ==================================================

with st.sidebar:

    st.title("MeetInsight AI")

    st.caption(
        "Assistant intelligent de comptes rendus"
    )

    st.divider()

    st.subheader("Configuration IA")

    st.write("**Modèle :**")
    st.code(DEFAULT_MODEL)

    st.write("**Prompting :** Few-shot")

    st.write("**Architecture :** Prompt Chaining")

    st.write("**Exécution :** Ollama local")

    st.divider()

    st.subheader("Fonctionnalités")

    st.write("• Résumé automatique")
    st.write("• Extraction des décisions")
    st.write("• Suivi des actions")
    st.write("• Traçabilité des sources")
    st.write("• Exportation PDF et TXT")

    st.divider()

    st.info(
        "Les transcriptions sont analysées localement "
        "sans recours à une API cloud."
    )


# ==================================================
# 5. EN-TETE PRINCIPAL
# ==================================================

st.markdown("""
<div class="hero">
    <h1>MeetInsight AI</h1>
    <p>
        Transformez vos transcriptions de réunions
        en comptes rendus structurés grâce à
        l'intelligence artificielle.
    </p>
</div>
""", unsafe_allow_html=True)


# ==================================================
# 6. FORMULAIRE DE REUNION
# ==================================================

st.header("1. Nouvelle réunion")

input_mode = st.radio(
    "Mode d'importation",
    [
        "Importer un fichier TXT",
        "Saisir une transcription"
    ],
    horizontal=True
)

with st.form("meeting_form"):

    col1, col2 = st.columns(2)

    with col1:

        titre = st.text_input(
            "Titre de la réunion",
            placeholder="Ex. Suivi du projet"
        )

    with col2:

        meeting_date = st.date_input(
            "Date de la réunion",
            value=None
        )

    participants_input = st.text_input(
        "Participants (facultatif)",
        placeholder="Mohamed, Yassine, Sara"
    )

    st.caption(
        "Si les participants ne sont pas renseignés, "
        "ils seront identifiés depuis la transcription."
    )

    uploaded_file = None
    manual_text = ""

    if input_mode == "Importer un fichier TXT":

        uploaded_file = st.file_uploader(
            "Importer une transcription",
            type=["txt"]
        )

    else:

        manual_text = st.text_area(
            "Transcription de la réunion",
            height=250,
            placeholder=(
                "Mohamed : Nous validons les tests samedi.\n"
                "Yassine : Je préparerai les scénarios."
            )
        )

    submitted = st.form_submit_button(
        "Générer le compte rendu",
        type="primary",
        use_container_width=True
    )


# ==================================================
# 7. EXECUTION DU PIPELINE INTELLIGENT
# ==================================================

if submitted:

    st.session_state.report = None

    try:

        if uploaded_file is not None:

            transcription = uploaded_file.getvalue().decode(
                "utf-8-sig"
            )

        else:

            transcription = manual_text

        if not transcription.strip():

            raise ValueError(
                "Veuillez fournir une transcription."
            )

        participants = [
            name.strip()

            for name in participants_input.split(",")

            if name.strip()
        ] or None

        date_value = (
            meeting_date.isoformat()
            if meeting_date
            else None
        )

        meeting_title = (
            titre.strip()
            or (
                uploaded_file.name.rsplit(".", 1)[0]
                if uploaded_file is not None
                else "Réunion"
            )
        )

        with st.spinner(
            "Analyse de la transcription et génération "
            "du compte rendu en cours..."
        ):

            report = analyze_meeting(
                transcription=transcription,
                titre=meeting_title,
                date=date_value,
                participants=participants,
                model=DEFAULT_MODEL
            )

        st.session_state.report = report

        st.session_state.report_version += 1

        st.success(
            "Compte rendu généré avec succès."
        )

    except UnicodeDecodeError:

        st.error(
            "Le fichier TXT doit être encodé en UTF-8."
        )

    except Exception as error:

        st.error(
            f"Erreur pendant l'analyse : {error}"
        )


# ==================================================
# 8. FONCTION D'AFFICHAGE DES SOURCES
# ==================================================

def show_sources(item):

    for source in item.get("sources", []):

        st.caption(
            f"{source['id']} - "
            f"{source['intervenant'] or 'Intervenant inconnu'}"
        )

        st.text(source["texte"])


# ==================================================
# 9. AFFICHAGE DU COMPTE RENDU
# ==================================================

if st.session_state.report is not None:

    original = st.session_state.report

    report = copy.deepcopy(original)

    version = st.session_state.report_version

    metadata = original["metadata"]

    meeting = original["reunion"]

    st.divider()

    st.header("2. Compte rendu généré")

    st.subheader(meeting["titre"])

    st.caption(
        "Participants : "
        + (
            ", ".join(meeting["participants"])
            or "Non renseignés"
        )
    )

    if meeting["date"]:

        st.caption(
            f"Date : {meeting['date']}"
        )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Décisions générées",
        len(original["decisions"])
    )

    col2.metric(
        "Actions générées",
        len(original["actions"])
    )

    col3.metric(
        "Participants",
        len(meeting["participants"])
    )

    col4.metric(
        "Temps de traitement",
        f"{metadata['duree_totale_s']:.2f} s"
    )

    st.caption(
        f"{metadata['nombre_segments']} segments | "
        f"{metadata['nombre_chunks']} chunks"
    )

    st.info(
        "Vérifiez et corrigez le compte rendu avant "
        "son exportation."
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Résumé",
        "Décisions",
        "Actions",
        "Sources"
    ])


    # ----------------------------------------------
    # ONGLET 1 : RESUME
    # ----------------------------------------------

    with tab1:

        st.subheader("Résumé de la réunion")

        report["resume"] = st.text_area(
            "Résumé modifiable",
            value=original["resume"],
            height=200,
            key=f"resume_{version}"
        )


    # ----------------------------------------------
    # ONGLET 2 : DECISIONS
    # ----------------------------------------------

    with tab2:

        st.subheader("Décisions prises")

        if not original["decisions"]:

            st.info(
                "Aucune décision identifiée."
            )

        for i, item in enumerate(original["decisions"]):

            report["decisions"][i]["decision"] = (
                st.text_area(
                    f"Décision {i + 1}",
                    value=item["decision"],
                    height=90,
                    key=f"decision_{version}_{i}"
                )
            )

        if original["decisions"]:

            st.caption(
                "Videz une décision incorrecte ou "
                "redondante pour la retirer de l'export."
            )


    # ----------------------------------------------
    # ONGLET 3 : ACTIONS
    # ----------------------------------------------

    with tab3:

        st.subheader("Actions à réaliser")

        if not original["actions"]:

            st.info(
                "Aucune action identifiée."
            )

        for i, item in enumerate(original["actions"]):

            with st.container(border=True):

                st.markdown(f"**Action {i + 1}**")

                report["actions"][i]["action"] = (
                    st.text_area(
                        "Description",
                        value=item["action"],
                        height=80,
                        key=f"action_{version}_{i}"
                    )
                )

                col1, col2 = st.columns(2)

                with col1:

                    report["actions"][i]["responsable"] = (
                        st.text_input(
                            "Responsable",
                            value=item["responsable"] or "",
                            key=f"owner_{version}_{i}"
                        ).strip() or None
                    )

                with col2:

                    report["actions"][i]["echeance"] = (
                        st.text_input(
                            "Échéance",
                            value=item["echeance"] or "",
                            key=f"deadline_{version}_{i}"
                        ).strip() or None
                    )

        if original["actions"]:

            st.caption(
                "Videz la description d'une action "
                "pour la retirer de l'export."
            )


    # ----------------------------------------------
    # ONGLET 4 : SOURCES
    # ----------------------------------------------

    with tab4:

        st.subheader("Sources originales")

        st.caption(
            "Ces passages sont issus de la transcription. "
            "Ils correspondent aux résultats générés "
            "avant les modifications manuelles."
        )

        for i, item in enumerate(original["decisions"]):

            with st.expander(
                f"Décision {i + 1} : {item['decision']}"
            ):

                show_sources(item)

        for i, item in enumerate(original["actions"]):

            with st.expander(
                f"Action {i + 1} : {item['action']}"
            ):

                show_sources(item)

        if not original["decisions"] and not original["actions"]:

            st.info(
                "Aucune source associée."
            )


    # ==================================================
    # 10. PREPARATION DU COMPTE RENDU MODIFIE
    # ==================================================

    report["decisions"] = [
        item for item in report["decisions"]
        if item["decision"].strip()
    ]

    report["actions"] = [
        item for item in report["actions"]
        if item["action"].strip()
    ]

    report["metadata"]["nombre_decisions"] = len(
        report["decisions"]
    )

    report["metadata"]["nombre_actions"] = len(
        report["actions"]
    )


    # ==================================================
    # 11. EXPORTATION
    # ==================================================

    st.divider()

    st.header("3. Exporter le compte rendu")

    st.caption(
        "Les documents incluent les corrections manuelles "
        "et les sources originales associées."
    )

    if not report["resume"].strip():

        st.warning(
            "Veuillez renseigner le résumé avant l'exportation."
        )

    else:

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                label="Télécharger le PDF",
                data=export_pdf(report),
                file_name="MeetInsight_Compte_Rendu.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        with col2:

            st.download_button(
                label="Télécharger le TXT",
                data=export_txt(report),
                file_name="MeetInsight_Compte_Rendu.txt",
                mime="text/plain",
                use_container_width=True
            )
