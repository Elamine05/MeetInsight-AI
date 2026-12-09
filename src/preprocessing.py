import json
import re
import textwrap
import unicodedata

import spacy

from config.settings import (
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)


# Segmentation légère des phrases françaises
nlp = spacy.blank("fr")
nlp.add_pipe("sentencizer")


# 1. Nettoyage de la transcription

def clean_transcription(text):

    text = unicodedata.normalize("NFC", text)

    text = text.replace("\ufeff", "")
    text = text.replace("\u200b", "")

    lines = []

    for line in text.splitlines():

        line = re.sub(r"[ \t]+", " ", line).strip()

        if line:
            lines.append(line)

    return "\n".join(lines)


# 2. Segmentation de la transcription

def segment_transcription(text, max_chars):

    segments = []

    for line in text.splitlines():

        # Identifier le nom de l'intervenant
        match = re.match(
            r"^([^\W\d_][\w .’'()-]{0,59})\s*:\s*(.+)$",
            line
        )

        if match:
            speaker = match.group(1).strip()
            content = match.group(2).strip()
        else:
            speaker = None
            content = line

        prefix = f"{speaker} : " if speaker else ""

        # Réserver une marge pour le nom et l'identifiant
        limit = max_chars - len(prefix) - 32

        if len(content) <= limit:

            parts = [content]

        else:

            # spaCy intervient sur les interventions longues
            parts = []

            for sentence in nlp(content).sents:

                parts.extend(
                    textwrap.wrap(
                        sentence.text.strip(),
                        width=limit,
                        break_long_words=True,
                        break_on_hyphens=False
                    )
                )

        for part in parts:

            segments.append({
                "id": f"S{len(segments) + 1:03d}",
                "intervenant": speaker,
                "texte": part
            })

    return segments


# 3. Reconstruction du texte avec ses sources

def render_segments(segments):

    lines = []

    for segment in segments:

        speaker = segment["intervenant"]

        prefix = f"{speaker} : " if speaker else ""

        lines.append(
            f'[{segment["id"]}] '
            f'{prefix}{segment["texte"]}'
        )

    return "\n".join(lines)


# 4. Découpage en chunks avec chevauchement

def create_chunks(segments, max_chars, overlap_chars):

    chunks = []
    current = []

    def save_chunk(items):

        chunks.append({
            "id": f"C{len(chunks) + 1:03d}",
            "segment_ids": [
                segment["id"]
                for segment in items
            ],
            "texte": render_segments(items)
        })

    for segment in segments:

        candidate = current + [segment]

        # Ajouter le segment si le budget le permet
        if len(render_segments(candidate)) <= max_chars:

            current = candidate

        else:

            if current:
                save_chunk(current)

            # Conserver les derniers segments en chevauchement
            overlap = []

            for previous in reversed(current):

                candidate_overlap = [previous] + overlap

                if (
                    len(render_segments(candidate_overlap))
                    <= overlap_chars
                    and
                    len(render_segments(
                        candidate_overlap + [segment]
                    )) <= max_chars
                ):
                    overlap = candidate_overlap

                else:
                    break

            current = overlap + [segment]

    if current:
        save_chunk(current)

    return chunks


# 5. Pipeline complet de prétraitement

def preprocess_transcription(
    text,
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP
):

    if chunk_size < 64:
        raise ValueError("La taille des chunks est trop faible.")

    if not 0 <= chunk_overlap < chunk_size:
        raise ValueError("Chevauchement invalide.")

    cleaned_text = clean_transcription(text)

    if not cleaned_text:
        raise ValueError("La transcription est vide.")

    # Estimation : environ 3 caractères par token
    max_chars = chunk_size * 3
    overlap_chars = chunk_overlap * 3

    segments = segment_transcription(
        cleaned_text,
        max_chars
    )

    chunks = create_chunks(
        segments,
        max_chars,
        overlap_chars
    )

    return {
        "texte_nettoye": cleaned_text,
        "nombre_segments": len(segments),
        "nombre_chunks": len(chunks),
        "segments": segments,
        "chunks": chunks
    }


# 6. Prétraitement du corpus

def process_corpus():

    PROCESSED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    files = sorted(RAW_DATA_DIR.glob("*.txt"))

    if not files:
        raise FileNotFoundError("Aucune transcription trouvée.")

    for file in files:

        text = file.read_text(encoding="utf-8")

        result = preprocess_transcription(text)

        result["id"] = file.stem

        output_path = (
            PROCESSED_DATA_DIR / f"{file.stem}.json"
        )

        output_path.write_text(
            json.dumps(
                result,
                ensure_ascii=False,
                indent=4
            ),
            encoding="utf-8"
        )

        print(
            f'{file.stem} : '
            f'{result["nombre_segments"]} segments | '
            f'{result["nombre_chunks"]} chunks'
        )

    print("\nPrétraitement terminé.")
    print("Transcriptions traitées :", len(files))
    print("Résultats :", PROCESSED_DATA_DIR)


if __name__ == "__main__":

    process_corpus()
