import pytest

from src.meeting_engine import (
    Decision,
    ActionItem,
    Extraction,
    MeetingReport,
    validate_sources,
    deduplicate,
    attach_sources
)


# Test 1 : Validation des sources

def test_validate_sources():

    extraction = Extraction(
        decisions=[
            Decision(
                decision="Lancer les tests samedi.",
                source_ids=["S001"]
            )
        ],
        actions=[]
    )

    validate_sources(
        extraction,
        ["S001", "S002"]
    )


# Test 2 : Détection d'une source inexistante

def test_invalid_source():

    extraction = Extraction(
        decisions=[
            Decision(
                decision="Lancer les tests samedi.",
                source_ids=["S999"]
            )
        ],
        actions=[]
    )

    with pytest.raises(ValueError):

        validate_sources(
            extraction,
            ["S001", "S002"]
        )


# Test 3 : Suppression des doublons

def test_deduplication():

    actions = [

        ActionItem(
            action="Préparer le rapport.",
            responsable="Omar",
            echeance="Avant vendredi",
            source_ids=["S001"]
        ),

        ActionItem(
            action="Préparer le rapport.",
            responsable="Omar",
            echeance="Avant vendredi",
            source_ids=["S002"]
        ),

        ActionItem(
            action="Préparer le rapport.",
            responsable="Omar",
            echeance="Avant lundi",
            source_ids=["S003"]
        )
    ]

    result = deduplicate(
        actions,
        ["action", "responsable", "echeance"]
    )

    # Les deux actions identiques sont fusionnées.
    assert len(result) == 2

    assert result[0].source_ids == [
        "S001",
        "S002"
    ]

    # Une échéance différente doit être conservée
    # pour permettre une consolidation ultérieure.
    assert result[1].echeance == "Avant lundi"


# Test 4 : Récupération du texte original

def test_attach_sources():

    report = MeetingReport(

        resume="Les tests sont prévus samedi.",

        decisions=[
            Decision(
                decision="Lancer les tests samedi.",
                source_ids=["S001"]
            )
        ],

        actions=[]
    )

    segments = [
        {
            "id": "S001",
            "intervenant": "Mohamed",
            "texte": "Nous validons les tests samedi."
        }
    ]

    result = attach_sources(
        report,
        segments
    )

    source = result["decisions"][0]["sources"][0]

    assert source["id"] == "S001"

    assert source["intervenant"] == "Mohamed"

    assert source["texte"] == (
        "Nous validons les tests samedi."
    )
