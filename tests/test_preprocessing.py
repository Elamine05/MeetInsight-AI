import pytest

from src.preprocessing import (
    clean_transcription,
    preprocess_transcription
)


# Test 1 : Nettoyage sans perte de sens

def test_clean_transcription():

    text = (
        "  Mohamed :   Nous ne validons pas la livraison.  "
        "\n\n"
        " Sara : Livraison prévue le 15 décembre. "
    )

    expected = (
        "Mohamed : Nous ne validons pas la livraison.\n"
        "Sara : Livraison prévue le 15 décembre."
    )

    assert clean_transcription(text) == expected


# Test 2 : Segmentation et identification des intervenants

def test_segmentation():

    text = (
        "Mohamed : Nous validons les tests samedi.\n"
        "Yassine : Je préparerai les scénarios avant vendredi.\n"
        "Sara : Je vais corriger les erreurs."
    )

    result = preprocess_transcription(text)

    assert result["nombre_segments"] == 3
    assert result["nombre_chunks"] == 1

    assert result["segments"][0]["id"] == "S001"

    assert (
        result["segments"][1]["intervenant"]
        == "Yassine"
    )

    assert (
        "avant vendredi"
        in result["segments"][1]["texte"]
    )


# Test 3 : Découpage des longues transcriptions

def test_chunking():

    text = "\n".join(
        f"Mohamed : Intervention {i} sur les tâches du projet."
        for i in range(100)
    )

    result = preprocess_transcription(
        text,
        chunk_size=100,
        chunk_overlap=30
    )

    chunks = result["chunks"]

    assert len(chunks) > 1

    # Vérifier le respect du budget en caractères
    for chunk in chunks:
        assert len(chunk["texte"]) <= 300

    # Vérifier qu'aucun segment n'est perdu
    original_ids = {
        segment["id"]
        for segment in result["segments"]
    }

    chunk_ids = {
        segment_id
        for chunk in chunks
        for segment_id in chunk["segment_ids"]
    }

    assert original_ids == chunk_ids

    # Vérifier le chevauchement
    assert (
        set(chunks[0]["segment_ids"])
        & set(chunks[1]["segment_ids"])
    )

    # Vérifier une intervention individuelle très longue
    long_turn = (
        "Sara : "
        + "Cette tâche doit être terminée vendredi. " * 100
    )

    long_result = preprocess_transcription(
        long_turn,
        chunk_size=100,
        chunk_overlap=30
    )

    assert long_result["nombre_chunks"] > 1

    assert all(
        len(chunk["texte"]) <= 300
        for chunk in long_result["chunks"]
    )

    assert all(
        segment["intervenant"] == "Sara"
        for segment in long_result["segments"]
    )

    assert sum(
        segment["texte"].count("vendredi")
        for segment in long_result["segments"]
    ) == 100


# Test 4 : Rejet d'une transcription vide

def test_empty_transcription():

    with pytest.raises(ValueError):

        preprocess_transcription(" \n\n ")
