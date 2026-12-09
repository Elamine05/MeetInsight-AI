import time
import ollama


MODELS = [
    "qwen3.5:4b-q4_K_M",
    "qwen2.5:7b-instruct-q4_K_M"
]


TRANSCRIPTION = """
Mohamed : Nous devons terminer le développement cette semaine.
Yassine : Je vais préparer les scénarios de test avant vendredi.
Mohamed : D'accord, nous avons décidé de lancer les tests samedi.
"""


PROMPT = f"""
Résume la transcription suivante en français.

Présente les informations importantes sans rien inventer.
Limite le résumé à trois phrases.

Transcription :
{TRANSCRIPTION}
"""


def run_test(model):

    print("\n" + "=" * 60)
    print("MEETINSIGHT AI - TEST OLLAMA")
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
        "options": {
            "temperature": 0.1,
            "num_ctx": 4096,
            "num_predict": 512
        },
        "keep_alive": 0
    }

    if model.startswith("qwen3.5"):
        parameters["think"] = False

    start = time.perf_counter()

    response = ollama.chat(**parameters)

    duration = time.perf_counter() - start

    print("\nRéponse du modèle :")
    print(response.message.content)

    print(f"\nTemps total : {duration:.2f} secondes")
    print("Tokens générés :", response.eval_count)

    if response.eval_count and response.eval_duration:
        speed = response.eval_count / (
            response.eval_duration / 1e9
        )

        print(f"Vitesse : {speed:.2f} tokens/s")

    if not response.message.content.strip():
        raise RuntimeError("Réponse vide.")

    print("\nTest terminé avec succès.")


if __name__ == "__main__":

    for model in MODELS:
        run_test(model)
