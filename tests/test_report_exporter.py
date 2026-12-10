from exporters.report_exporter import (
    export_pdf,
    export_txt
)


def create_sample_report():

    return {
        "reunion": {
            "titre": "Réunion de test",
            "date": "2026-12-10",
            "participants": [
                "Mohamed",
                "Yassine"
            ]
        },

        "resume": (
            "Les tests du projet sont confirmés."
        ),

        "decisions": [
            {
                "decision": "Lancer les tests samedi.",
                "source_ids": ["S001"],
                "sources": [
                    {
                        "id": "S001",
                        "intervenant": "Mohamed",
                        "texte": (
                            "Nous validons les tests samedi."
                        )
                    }
                ]
            }
        ],

        "actions": [
            {
                "action": "Préparer les scénarios.",
                "responsable": "Yassine",
                "echeance": "Avant vendredi",
                "source_ids": ["S002"],
                "sources": [
                    {
                        "id": "S002",
                        "intervenant": "Yassine",
                        "texte": (
                            "Je préparerai les scénarios "
                            "avant vendredi."
                        )
                    }
                ]
            }
        ]
    }


# ==================================================
# TEST 1 : EXPORTATION TXT
# ==================================================

def test_export_txt():

    report = create_sample_report()

    content = export_txt(report).decode("utf-8")

    assert "MEETINSIGHT AI" in content

    assert "Réunion de test" in content

    assert "Lancer les tests samedi." in content

    assert "Préparer les scénarios." in content

    assert "Yassine" in content

    assert "Avant vendredi" in content

    assert "Source S001" in content

    assert "Source S002" in content


# ==================================================
# TEST 2 : EXPORTATION PDF
# ==================================================

def test_export_pdf():

    report = create_sample_report()

    content = export_pdf(report)

    assert isinstance(content, bytes)

    assert content.startswith(b"%PDF-")

    assert content.rstrip().endswith(b"%%EOF")


# ==================================================
# TEST 3 : ABSENCE DE DECISIONS ET ACTIONS
# ==================================================

def test_export_empty_items():

    report = create_sample_report()

    report["decisions"] = []

    report["actions"] = []

    content = export_txt(report).decode("utf-8")

    assert "Aucune décision identifiée." in content

    assert "Aucune action identifiée." in content

    pdf_content = export_pdf(report)

    assert pdf_content.startswith(b"%PDF-")
