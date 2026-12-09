import time
import ollama

from pydantic import BaseModel


MODELS = [
    "qwen3.5:4b-q4_K_M",
    "qwen2.5:7b-instruct-q4_K_M"
]


class ActionItem(BaseModel):
    action: str
    responsable: str | None
    echeance: str | None


class MeetingReport(BaseModel):
    resume: str
    decisions: list[str]
    actions: list[ActionItem]


TRANSCRIPTION = """
Mohamed : Nous faisons le point sur la préparation des tests.

Yassine : Je vais préparer les scénarios de test avant vendredi.

Mohamed : D'accord, nous avons décidé de lancer les tests samedi.

Sara : Je vais corriger les erreurs de l'interface.

Mohamed : Très bien.
"""


PROMPT = f"""
Tu es un assistant intelligent de comptes rendus de réunion.

Analyse la transcription suivante.

Consignes :
- Génère un résumé en français.
- Extrais uniquement les décisions validées.
- Extrais les actions à réaliser.
- Identifie les responsables et les échéances.
- N'invente aucune information.
- Utilise null si le responsable ou l'échéance
  n'est pas précisé.
- Respecte le schéma JSON demandé.

Transcription :

{TRANSCRIPTION}
"""


def run_structured_test(model):

    print("\n" + "=" * 60)
    print("MEETINSIGHT AI - STRUCTURED OUTPUT")
    print("=" * 60)
    print("Modèle :", model, flush=True)

    parameters = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": PROMPT
            }
        ],
        "format": MeetingReport.model_json_schema(),
        "options": {
            "temperature": 0.1,
            "num_ctx": 4096,
            "num_predict": 1024
        },
        "keep_alive": 0
    }

    if model.startswith("qwen3.5"):
        parameters["think"] = False

    start = time.perf_counter()

    response = ollama.chat(**parameters)

    report = MeetingReport.model_validate_json(
        response.message.content
    )

    duration = time.perf_counter() - start

    print("\nCompte rendu généré :")
    print(report.model_dump_json(indent=4))

    print(f"\nTemps total : {duration:.2f} secondes")
    print("Tokens générés :", response.eval_count)

    if response.eval_count and response.eval_duration:
        speed = response.eval_count / (
            response.eval_duration / 1e9
        )

        print(f"Vitesse : {speed:.2f} tokens/s")

    print("\nValidation Pydantic : OK")
    print("Test terminé avec succès.")


if __name__ == "__main__":

    failed = False

    for model in MODELS:

        try:
            run_structured_test(model)

        except Exception as error:
            failed = True
            print(f"Échec du test pour {model} : {error}")

    if failed:
        raise SystemExit(1)
