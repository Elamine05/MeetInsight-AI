import pytest

from src import pipeline


# Test 1 : Intégration du pipeline

def test_analyze_meeting(monkeypatch):

    def fake_engine(preprocessed, model):

        assert preprocessed["nombre_segments"] == 2
        assert preprocessed["nombre_chunks"] == 1

        return {
            "resume": "Les tests sont prévus samedi.",
            "decisions": [],
            "actions": [],
            "metadata": {
                "model": model
            }
        }

    monkeypatch.setattr(
        pipeline,
        "generate_meeting_report",
        fake_engine
    )

    transcription = (
        "Mohamed : Nous validons les tests samedi.\n"
        "Yassine : Je préparerai les scénarios."
    )

    report = pipeline.analyze_meeting(
        transcription,
        titre="Suivi du projet"
    )

    assert report["reunion"]["titre"] == "Suivi du projet"

    assert report["reunion"]["participants"] == [
        "Mohamed",
        "Yassine"
    ]

    assert report["reunion"]["date"] is None

    assert report["resume"] == (
        "Les tests sont prévus samedi."
    )

    assert "duree_totale_s" in report["metadata"]


# Test 2 : Gestion d'un fichier inexistant

def test_missing_file(tmp_path):

    file_path = tmp_path / "inexistant.txt"

    with pytest.raises(FileNotFoundError):

        pipeline.analyze_file(file_path)
