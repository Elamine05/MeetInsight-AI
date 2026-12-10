# MeetInsight AI

## Assistant intelligent de comptes rendus de réunion

MeetInsight AI est une application basée sur l'intelligence
artificielle générative permettant de transformer une
transcription de réunion en un compte rendu structuré.

Le système génère automatiquement un résumé, identifie les
décisions prises et extrait les actions à réaliser ainsi que
leurs responsables et leurs échéances.

## 1. Objectifs du projet

- Automatiser la rédaction des comptes rendus.
- Extraire les décisions finales.
- Identifier les actions à réaliser.
- Associer les responsables et les échéances.
- Assurer la traçabilité des informations extraites.
- Permettre une validation humaine avant diffusion.

## 2. Fonctionnalités

- Importation de transcriptions au format TXT.
- Saisie manuelle des transcriptions.
- Prétraitement et segmentation du texte.
- Découpage en chunks.
- Génération automatique de résumés.
- Extraction des décisions et des actions.
- Identification des responsables et des échéances.
- Consolidation des résultats.
- Association des sources originales.
- Modification manuelle des comptes rendus.
- Exportation PDF et TXT.

## 3. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python 3.13 | Développement principal |
| Ollama | Exécution locale des LLM |
| Qwen3.5 4B | Modèle principal |
| Qwen2.5 7B Instruct | Modèle comparatif |
| spaCy | Prétraitement linguistique |
| Regex | Nettoyage et segmentation |
| Pydantic | Validation des réponses structurées |
| Streamlit | Interface utilisateur |
| CSS | Personnalisation graphique |
| ReportLab | Exportation PDF |
| Pandas | Analyse des données |
| Altair | Visualisation des résultats |
| ROUGE | Évaluation des résumés |
| Pytest | Tests automatisés |
| Git et GitHub | Gestion des versions |

## 4. Architecture

Le projet repose sur une architecture Python modulaire.

```mermaid
flowchart TD
    A[Transcription TXT ou saisie manuelle]
    B[Prétraitement et segmentation]
    C[Découpage en chunks]
    D[Extraction Few-shot]
    E[Génération du résumé]
    F[Consolidation des résultats]
    G[Validation et association des sources]
    H[Compte rendu structuré]
    I[Interface Streamlit]
    J[Validation humaine]
    K[Export PDF et TXT]

    A --> B --> C --> D --> E --> F
    F --> G --> H --> I --> J --> K
```

Le moteur intelligent utilise une stratégie combinant
Few-shot Prompting et Prompt Chaining.

Les réponses du modèle sont validées avec Pydantic.
Les identifiants des segments permettent de retrouver
les passages originaux associés aux résultats.

## 5. Organisation du projet

```text
MeetInsight-AI/
├── app.py
├── config/
│   └── settings.py
├── src/
│   ├── preprocessing.py
│   ├── meeting_engine.py
│   └── pipeline.py
├── exporters/
│   └── report_exporter.py
├── data/
│   ├── raw/
│   ├── processed/
│   ├── references/
│   └── splits/
├── notebooks/
│   ├── 02_analyse_donnees.ipynb
│   ├── 03_experimentation_llm.ipynb
│   └── 08_evaluation_performances.ipynb
├── evaluation/
│   └── results/
├── tests/
├── docs/
├── requirements.txt
└── README.md
```

## 6. Installation

### Prérequis

- Python 3.13
- Git
- Ollama

### Cloner le dépôt

```powershell
git clone https://github.com/Elamine05/MeetInsight-AI.git

cd MeetInsight-AI
```

### Créer un environnement virtuel

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### Installer les dépendances

```powershell
python -m pip install -r requirements.txt

python -m pip check
```

### Télécharger le modèle principal

```powershell
ollama pull qwen3.5:4b-q4_K_M
```

Le modèle suivant est nécessaire uniquement pour reproduire
la comparaison des deux modèles de la partie expérimentale :

```powershell
ollama pull qwen2.5:7b-instruct-q4_K_M
```

Vérifier les modèles disponibles :

```powershell
ollama list
```

## 7. Lancement de l'application

Vérifier qu'Ollama est démarré, puis exécuter :

```powershell
python -m streamlit run app.py
```

L'application est accessible à l'adresse :

http://localhost:8501

## 8. Utilisation

1. Saisir les informations de la réunion.
2. Importer un fichier TXT ou saisir une transcription.
3. Générer le compte rendu.
4. Consulter le résumé, les décisions et les actions.
5. Vérifier les sources originales.
6. Corriger les informations si nécessaire.
7. Télécharger le compte rendu en PDF ou TXT.

## 9. Utilisation en ligne de commande

Le pipeline peut également être exécuté sans l'interface :

```powershell
python -m src.pipeline data/raw/reunion_002.txt
```

## 10. Corpus expérimental

Le corpus est constitué de dix transcriptions simulées
et de leurs comptes rendus de référence.

Répartition :

- Développement : 3 réunions.
- Validation : 2 réunions.
- Test : 5 réunions.

Cette séparation permet de distinguer les données utilisées
pour construire les prompts, sélectionner la configuration
et mesurer les performances finales.

## 11. Évaluation scientifique

Deux approches sont comparées :

- Baseline : génération directe avec Few-shot Prompting.
- MeetInsight AI : pipeline intelligent complet.

Les deux approches utilisent le même modèle principal.

Les métriques étudiées sont :

- ROUGE-1, ROUGE-2 et ROUGE-L.
- Précision, rappel et F1-score.
- Exactitude des responsables.
- Exactitude des échéances.
- Validité et pertinence des sources.
- Taux de génération réussie.
- Temps de traitement.

Les résultats détaillés sont disponibles dans :

```text
evaluation/results/
```

Le notebook d'évaluation est disponible dans :

```text
notebooks/08_evaluation_performances.ipynb
```

Les résultats montrent que la baseline obtient de meilleurs
scores d'extraction et de proximité lexicale sur le corpus
étudié.

MeetInsight AI apporte cependant une structuration modulaire,
la traçabilité des informations, la validation humaine et
des fonctionnalités d'exportation.

L'évaluation ne démontre pas une supériorité systématique
du pipeline sur la baseline.

L'annotation sémantique des prédictions a été préparée
avec l'assistance d'une IA générative. Les correspondances
doivent être confirmées par les membres du projet.

## 12. Tests automatisés

Exécuter :

```powershell
python -m pytest tests/ -v
```

Les tests couvrent :

- Le nettoyage des transcriptions.
- La segmentation.
- Le découpage en chunks.
- La gestion des entrées vides.
- La validation des identifiants des sources.
- La suppression des doublons exacts.
- L'association des sources originales.
- L'intégration du pipeline.
- La génération des documents PDF et TXT.

## 13. Confidentialité

Le modèle est exécuté localement avec Ollama.

Les transcriptions sont analysées sans recours à une API
d'intelligence artificielle distante.

## 14. Limites

- Corpus expérimental de taille réduite.
- Possibilité d'hallucinations du LLM.
- Risque d'omission de certaines informations.
- Risque de confusion entre décisions et actions.
- Fenêtre de contexte limitée.
- Temps de traitement dépendant du matériel.
- Traitement des très longues transcriptions non validé.
- Les sources valides ne garantissent pas à elles seules
  la fidélité sémantique des résultats.

Une validation humaine reste recommandée avant la
diffusion d'un compte rendu.

## 15. Perspectives

- Élargissement du corpus à des réunions réelles anonymisées.
- Amélioration des stratégies de prompting.
- Comparaison avec d'autres modèles de langage.
- Amélioration de la consolidation des longues réunions.
- Vérification sémantique des sources.
- Support de formats supplémentaires.
- Intégration d'un assistant conversationnel.

## 16. Conclusion

MeetInsight AI constitue un prototype fonctionnel
d'assistance à la rédaction de comptes rendus de réunion,
combinant intelligence artificielle générative,
traitement automatique du langage naturel,
validation structurée et interface interactive.