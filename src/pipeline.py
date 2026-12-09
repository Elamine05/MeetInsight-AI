import json
import time
import argparse

from pathlib import Path

from config.settings import DEFAULT_MODEL

from src.preprocessing import preprocess_transcription
from src.meeting_engine import generate_meeting_report


# 1. Pipeline principal

def analyze_meeting(
    transcription,
    titre="Réunion",
    date=None,
    participants=None,
    model=DEFAULT_MODEL
):

    start = time.perf_counter()

    # Prétraitement
    preprocessed = preprocess_transcription(
        transcription
    )

    # Identification des participants
    if participants is None:

        participants = list(
            dict.fromkeys(
                segment["intervenant"]
                for segment in preprocessed["segments"]
                if segment["intervenant"]
            )
        )

    # Génération intelligente du compte rendu
    report = generate_meeting_report(
        preprocessed,
        model=model
    )

    # Informations générales de la réunion
    report["reunion"] = {
        "titre": titre,
        "date": date,
        "participants": participants
    }

    # Informations techniques
    report["metadata"]["duree_totale_s"] = round(
        time.perf_counter() - start,
        2
    )

    return report


# 2. Analyse depuis un fichier TXT

def analyze_file(
    file_path,
    titre=None,
    date=None,
    participants=None,
    model=DEFAULT_MODEL
):

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Fichier introuvable : {file_path}"
        )

    if file_path.suffix.lower() != ".txt":
        raise ValueError(
            "Seuls les fichiers TXT sont acceptés."
        )

    transcription = file_path.read_text(
        encoding="utf-8-sig"
    )

    return analyze_meeting(
        transcription=transcription,
        titre=titre or file_path.stem,
        date=date,
        participants=participants,
        model=model
    )


# 3. Exécution depuis le terminal

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="MeetInsight AI"
    )

    parser.add_argument(
        "fichier",
        help="Chemin vers la transcription TXT"
    )

    parser.add_argument(
        "--titre",
        default=None
    )

    parser.add_argument(
        "--date",
        default=None
    )

    args = parser.parse_args()

    print("=" * 60)
    print("MEETINSIGHT AI - PIPELINE GLOBAL")
    print("=" * 60)

    print("Modèle :", DEFAULT_MODEL)
    print("Fichier :", args.fichier)
    print("Analyse en cours...\n", flush=True)

    report = analyze_file(
        file_path=args.fichier,
        titre=args.titre,
        date=args.date
    )

    print(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=4
        )
    )
