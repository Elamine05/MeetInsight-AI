import json
import time

import ollama

from pydantic import BaseModel, ConfigDict, Field

from config.settings import (
    DEFAULT_MODEL,
    TEMPERATURE,
    CONTEXT_LENGTH,
    NUM_PREDICT,
    SEED,
    PROCESSED_DATA_DIR
)


# ==================================================
# 1. STRUCTURES DES REPONSES
# ==================================================

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Decision(StrictModel):
    decision: str
    source_ids: list[str] = Field(min_length=1)


class ActionItem(StrictModel):
    action: str
    responsable: str | None
    echeance: str | None
    source_ids: list[str] = Field(min_length=1)


class Extraction(StrictModel):
    decisions: list[Decision]
    actions: list[ActionItem]


class Summary(StrictModel):
    resume: str


class MeetingReport(Extraction):
    resume: str


# ==================================================
# 2. PROMPT FEW-SHOT
# ==================================================

EXTRACTION_INSTRUCTIONS = """
Tu es un assistant spécialisé dans les comptes rendus de réunion.

Extrais uniquement les décisions finales et les actions à réaliser
de la transcription fournie.

DECISIONS :
- Ignore les propositions non validées.
- Distingue une décision collective d'une action individuelle.
- Regroupe les décisions portant sur le même sujet.
- Conserve la dernière décision validée en cas de modification.
- Ne présente pas une ancienne date annulée comme une décision
  indépendante lorsqu'elle est remplacée par une date finale.
- Conserve les annulations indépendantes explicitement validées.
- Respecte les négations.

ACTIONS :
- Identifie chaque tâche à réaliser.
- Identifie son responsable et son échéance.
- Conserve les échéances exactes, notamment les mots "avant" et "au plus tard".
- Aujourd'hui, demain, ce soir et la semaine prochaine sont
  des échéances valides.
- Ne transforme pas une échéance relative en date absolue.
- Utilise null uniquement si l'information est réellement absente.

SOURCES :
- Associe chaque décision et action aux segments qui la justifient.
- Utilise uniquement les identifiants de la nouvelle transcription.
- N'invente aucune information.
- Utilise une liste vide si aucune décision ou action n'est présente.

Respecte strictement le format JSON demandé.
"""


FEW_SHOT_EXAMPLES = """
EXEMPLE 1 : Décision et actions

[E1S004] Mohamed : Nous validons le lancement des tests pour samedi.
[E1S005] Yassine : Je préparerai les scénarios de test aujourd'hui.
[E1S006] Sara : Je vais corriger les erreurs de l'interface.

Réponse :
{
  "decisions": [
    {
      "decision": "Lancer les tests samedi.",
      "source_ids": ["E1S004"]
    }
  ],
  "actions": [
    {
      "action": "Préparer les scénarios de test.",
      "responsable": "Yassine",
      "echeance": "Aujourd'hui",
      "source_ids": ["E1S005"]
    },
    {
      "action": "Corriger les erreurs de l'interface.",
      "responsable": "Sara",
      "echeance": null,
      "source_ids": ["E1S006"]
    }
  ]
}

EXEMPLE 2 : Proposition rejetée

[E2S002] Mehdi : Je propose de lancer une campagne à la télévision.
[E2S003] Imane : Le budget ne permet pas cette option.
[E2S006] Imane : D'accord, nous validons Instagram et LinkedIn uniquement.
[E2S007] Sofia : Je préparerai les visuels avant jeudi.
[E2S008] Mehdi : Je rédigerai les publications avant vendredi.
[E2S009] Imane : Nous ne lançons pas encore de campagne payante.

Réponse :
{
  "decisions": [
    {
      "decision": "Utiliser uniquement Instagram et LinkedIn.",
      "source_ids": ["E2S006"]
    },
    {
      "decision": "Ne pas lancer de campagne payante pour le moment.",
      "source_ids": ["E2S009"]
    }
  ],
  "actions": [
    {
      "action": "Préparer les visuels.",
      "responsable": "Sofia",
      "echeance": "Avant jeudi",
      "source_ids": ["E2S007"]
    },
    {
      "action": "Rédiger les publications.",
      "responsable": "Mehdi",
      "echeance": "Avant vendredi",
      "source_ids": ["E2S008"]
    }
  ]
}

EXEMPLE 3 : Informations manquantes

[E3S008] Mohamed : Nous confirmons la suspension des déploiements.
[E3S009] Mohamed : Aucun redémarrage général ne sera effectué avant le diagnostic.
[E3S010] Yassine : Je vais analyser les journaux avant 15 heures.
[E3S011] Sara : Je préparerai une sauvegarde avant 14 heures.
[E3S012] Mohamed : Il faudra également rédiger un rapport d'incident.
[E3S013] Sara : Nous n'avons pas encore désigné son responsable.

Réponse :
{
  "decisions": [
    {
      "decision": "Suspendre les nouveaux déploiements.",
      "source_ids": ["E3S008"]
    },
    {
      "decision": "Ne pas effectuer de redémarrage général avant le diagnostic.",
      "source_ids": ["E3S009"]
    }
  ],
  "actions": [
    {
      "action": "Analyser les journaux.",
      "responsable": "Yassine",
      "echeance": "Avant 15 heures",
      "source_ids": ["E3S010"]
    },
    {
      "action": "Préparer une sauvegarde.",
      "responsable": "Sara",
      "echeance": "Avant 14 heures",
      "source_ids": ["E3S011"]
    },
    {
      "action": "Rédiger un rapport d'incident.",
      "responsable": null,
      "echeance": null,
      "source_ids": ["E3S012", "E3S013"]
    }
  ]
}
"""


# ==================================================
# 3. COMMUNICATION AVEC OLLAMA
# ==================================================

def call_llm(prompt, schema, model=DEFAULT_MODEL):

    # Estimation du budget de contexte
    estimated_tokens = (len(prompt) + 2) // 3

    if estimated_tokens + NUM_PREDICT + 256 > CONTEXT_LENGTH:
        raise ValueError(
            "Le prompt dépasse le budget de contexte estimé."
        )

    parameters = {
        "model": model,

        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],

        "format": schema.model_json_schema(),

        "options": {
            "temperature": TEMPERATURE,
            "num_ctx": CONTEXT_LENGTH,
            "num_predict": NUM_PREDICT,
            "seed": SEED
        },

        "keep_alive": "5m"
    }

    if model.startswith("qwen3.5"):
        parameters["think"] = False

    response = ollama.chat(**parameters)

    if response.done_reason == "length":
        raise ValueError(
            "La réponse du modèle a été tronquée."
        )

    return schema.model_validate_json(
        response.message.content
    )


# ==================================================
# 4. EXTRACTION DES DECISIONS ET ACTIONS
# ==================================================

def extract_information(chunk, model=DEFAULT_MODEL):

    prompt = f"""
{EXTRACTION_INSTRUCTIONS}

{FEW_SHOT_EXAMPLES}

NOUVELLE TRANSCRIPTION :

{chunk["texte"]}

Analyse uniquement cette nouvelle transcription.
Ne réutilise aucune information des exemples.
Utilise uniquement les identifiants de ses segments.
"""

    extraction = call_llm(
        prompt,
        Extraction,
        model
    )

    validate_sources(
        extraction,
        chunk["segment_ids"]
    )

    return extraction


# ==================================================
# 5. GENERATION DU RESUME
# ==================================================

def generate_summary(
    chunk,
    extraction,
    model=DEFAULT_MODEL
):

    prompt = f"""
    Tu es un assistant de comptes rendus de réunion.

    Rédige un résumé professionnel en français,
    composé de 2 à 4 phrases complètes.

    Consignes :
    - Présente le sujet principal de la réunion.
    - Mentionne les décisions finales importantes.
    - Synthétise les actions principales.
    - Respecte les dates et les échéances.
    - Évite les répétitions.
    - Utilise des phrases grammaticalement correctes.
    - N'invente aucune information, cause ou justification.
    - Ne présente pas les anciennes décisions comme valides.
    - La transcription originale reste la source de vérité.

    Transcription :
    {chunk["texte"]}

    Informations extraites :
    {extraction.model_dump_json()}

    Génère uniquement le résumé dans le format JSON demandé.
    """

    summary = call_llm(
        prompt,
        Summary,
        model
    )

    if not summary.resume.strip():
        raise ValueError("Le résumé généré est vide.")

    return summary.resume.strip()


# ==================================================
# 6. VERIFICATION DES SOURCES
# ==================================================

def validate_sources(extraction, allowed_ids):

    allowed_ids = set(allowed_ids)

    for item in extraction.decisions + extraction.actions:

        for source_id in item.source_ids:

            if source_id not in allowed_ids:

                raise ValueError(
                    f"Source inconnue : {source_id}"
                )


# ==================================================
# 7. SUPPRESSION DES DOUBLONS EXACTS
# ==================================================

def normalize(text):

    if text is None:
        return None

    return " ".join(
        text.strip().casefold().rstrip(".").split()
    )


def deduplicate(items, fields):

    unique = {}

    for item in items:

        key = tuple(
            normalize(getattr(item, field))
            for field in fields
        )

        if key not in unique:

            unique[key] = item.model_copy(deep=True)

        else:

            unique[key].source_ids = list(
                dict.fromkeys(
                    unique[key].source_ids
                    + item.source_ids
                )
            )

    return list(unique.values())


# ==================================================
# 8. CONSOLIDATION DES CHUNKS
# ==================================================

def consolidate_reports(reports, model=DEFAULT_MODEL):

    if len(reports) == 1:

        final_report = reports[0]

    else:

        reports_json = json.dumps(
            [report.model_dump() for report in reports],
            ensure_ascii=False
        )

        prompt = f"""
Fusionne les comptes rendus suivants.

Ils sont présentés dans l'ordre chronologique
de la transcription originale.

Consignes :
- Produis un résumé global fidèle.
- Fusionne les décisions et actions identiques.
- Conserve les décisions et échéances finales.
- Retire les actions explicitement annulées.
- Ne fusionne pas des actions différentes.
- Respecte les responsables et les dates.
- Conserve les identifiants des sources justificatives.
- N'invente aucune information.

Comptes rendus :
{reports_json}
"""

        final_report = call_llm(
            prompt,
            MeetingReport,
            model
        )

        allowed_ids = {
            source_id

            for report in reports

            for item in report.decisions + report.actions

            for source_id in item.source_ids
        }

        validate_sources(
            final_report,
            allowed_ids
        )

    final_report.decisions = deduplicate(
        final_report.decisions,
        ["decision"]
    )

    final_report.actions = deduplicate(
        final_report.actions,
        ["action", "responsable", "echeance"]
    )

    return final_report


# ==================================================
# 9. ASSOCIATION DES SOURCES ORIGINALES
# ==================================================

def attach_sources(report, segments):

    segment_map = {
        segment["id"]: segment
        for segment in segments
    }

    validate_sources(
        report,
        segment_map.keys()
    )

    result = report.model_dump()

    for category in ["decisions", "actions"]:

        for item in result[category]:

            item["sources"] = [
                segment_map[source_id]

                for source_id in dict.fromkeys(
                    item["source_ids"]
                )
            ]

    return result


# ==================================================
# 10. MOTEUR INTELLIGENT COMPLET
# ==================================================

def generate_meeting_report(
    preprocessed,
    model=DEFAULT_MODEL
):

    start = time.perf_counter()

    partial_reports = []

    for chunk in preprocessed["chunks"]:

        extraction = extract_information(
            chunk,
            model
        )

        resume = generate_summary(
            chunk,
            extraction,
            model
        )

        partial_reports.append(
            MeetingReport(
                resume=resume,
                decisions=extraction.decisions,
                actions=extraction.actions
            )
        )

    if not partial_reports:
        raise ValueError("Aucun chunk à traiter.")

    final_report = consolidate_reports(
        partial_reports,
        model
    )

    result = attach_sources(
        final_report,
        preprocessed["segments"]
    )

    result["metadata"] = {
        "model": model,
        "strategie": "few-shot + prompt chaining",
        "nombre_segments": preprocessed["nombre_segments"],
        "nombre_chunks": preprocessed["nombre_chunks"],
        "nombre_decisions": len(result["decisions"]),
        "nombre_actions": len(result["actions"]),
        "duree_s": round(
            time.perf_counter() - start,
            2
        )
    }

    return result


# ==================================================
# 11. TEST REEL SUR UNE REUNION DE VALIDATION
# ==================================================

if __name__ == "__main__":

    file = PROCESSED_DATA_DIR / "reunion_008.json"

    preprocessed = json.loads(
        file.read_text(encoding="utf-8")
    )

    print("MEETINSIGHT AI - MOTEUR INTELLIGENT")
    print("Modèle :", DEFAULT_MODEL)
    print("Réunion : reunion_008")
    print("Génération du compte rendu...\n", flush=True)

    report = generate_meeting_report(preprocessed)

    print(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=4
        )
    )
