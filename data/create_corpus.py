import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent
RAW_DIR = DATA_DIR / "raw"
REFERENCES_DIR = DATA_DIR / "references"

RAW_DIR.mkdir(parents=True, exist_ok=True)
REFERENCES_DIR.mkdir(parents=True, exist_ok=True)


def action(description, responsable=None, echeance=None):
    return {
        "action": description,
        "responsable": responsable,
        "echeance": echeance
    }


CORPUS = [

    # REUNION 001
    {
        "id": "reunion_001",
        "titre": "Suivi du projet informatique",
        "domaine": "Informatique",
        "difficulte": "Simple",

        "transcription": """
Mohamed : Nous devons organiser la phase de test de notre application.
Yassine : Le développement des fonctionnalités principales est terminé.
Sara : Il reste quelques erreurs dans l'interface.
Mohamed : Nous validons le lancement des tests pour samedi.
Yassine : Je préparerai les scénarios de test avant vendredi.
Sara : Je vais corriger les erreurs de l'interface.
Mohamed : Très bien, nous retenons cette organisation.
""",

        "resume": (
            "L'équipe a préparé la phase de test de l'application. "
            "Le lancement des tests est fixé à samedi et les tâches "
            "préparatoires ont été réparties."
        ),

        "decisions": [
            "Lancer les tests samedi."
        ],

        "actions": [
            action("Préparer les scénarios de test.",
                   "Yassine", "Avant vendredi"),

            action("Corriger les erreurs de l'interface.",
                   "Sara")
        ]
    },

    # REUNION 002
    {
        "id": "reunion_002",
        "titre": "Organisation d'une formation",
        "domaine": "Ressources humaines",
        "difficulte": "Simple",

        "transcription": """
Nadia : Nous devons organiser une formation Python pour les nouveaux employés.
Karim : La salle est disponible mardi prochain.
Nadia : Nous confirmons donc la formation pour mardi prochain.
Amine : Je préparerai les supports pédagogiques avant lundi.
Karim : Je vais réserver la salle aujourd'hui.
Nadia : Merci, nous pouvons clôturer la réunion.
""",

        "resume": (
            "Une formation Python destinée aux nouveaux employés "
            "est confirmée pour mardi prochain. Les supports "
            "pédagogiques et la réservation de la salle sont à préparer."
        ),

        "decisions": [
            "Organiser la formation Python mardi prochain."
        ],

        "actions": [
            action("Préparer les supports pédagogiques.",
                   "Amine", "Avant lundi"),

            action("Réserver la salle.",
                   "Karim", "Aujourd'hui")
        ]
    },

    # REUNION 003
    {
        "id": "reunion_003",
        "titre": "Préparation d'une présentation",
        "domaine": "Gestion de projet",
        "difficulte": "Simple",

        "transcription": """
Salma : La présentation du projet doit être préparée.
Omar : Je propose une durée de quinze minutes.
Salma : D'accord, nous retenons une présentation de quinze minutes.
Lina : Je préparerai les diapositives avant mercredi.
Omar : Je réaliserai la démonstration vendredi.
Salma : Il faudra également prévoir une répétition générale.
""",

        "resume": (
            "L'équipe a validé une présentation de quinze minutes. "
            "Les diapositives, la démonstration et une répétition "
            "générale doivent être préparées."
        ),

        "decisions": [
            "Retenir une présentation de quinze minutes."
        ],

        "actions": [
            action("Préparer les diapositives.",
                   "Lina", "Avant mercredi"),

            action("Réaliser la démonstration.",
                   "Omar", "Vendredi"),

            action("Prévoir une répétition générale.")
        ]
    },

    # REUNION 004
    {
        "id": "reunion_004",
        "titre": "Lancement d'une campagne marketing",
        "domaine": "Marketing",
        "difficulte": "Intermédiaire",

        "transcription": """
Imane : Nous devons choisir le canal principal de notre campagne.
Mehdi : Je propose de lancer une campagne à la télévision.
Imane : Le budget ne permet pas cette option.
Sofia : Les réseaux sociaux seraient plus accessibles.
Mehdi : Nous pouvons commencer avec Instagram et LinkedIn.
Imane : D'accord, nous validons Instagram et LinkedIn uniquement.
Sofia : Je préparerai les visuels avant jeudi.
Mehdi : Je rédigerai les publications avant vendredi.
Imane : Nous ne lançons pas encore de campagne payante.
Sofia : Très bien, nous commencerons avec les publications organiques.
""",

        "resume": (
            "La campagne marketing sera réalisée sur Instagram "
            "et LinkedIn avec des publications organiques. "
            "La télévision et le lancement immédiat d'une "
            "campagne payante ne sont pas retenus."
        ),

        "decisions": [
            "Utiliser uniquement Instagram et LinkedIn.",
            "Ne pas lancer de campagne payante pour le moment."
        ],

        "actions": [
            action("Préparer les visuels.",
                   "Sofia", "Avant jeudi"),

            action("Rédiger les publications.",
                   "Mehdi", "Avant vendredi")
        ]
    },

    # REUNION 005
    {
        "id": "reunion_005",
        "titre": "Recrutement de stagiaires",
        "domaine": "Ressources humaines",
        "difficulte": "Intermédiaire",

        "transcription": """
Nadia : Nous avons reçu plusieurs candidatures pour les stages.
Amine : Je propose de recruter quatre stagiaires.
Hassan : Nous ne disposons que de deux postes disponibles.
Nadia : Nous validons donc le recrutement de deux stagiaires.
Amine : Je sélectionnerai les CV avant lundi.
Hassan : Je préparerai les questions techniques.
Nadia : Les entretiens auront lieu mercredi, c'est confirmé.
Amine : Il faudra aussi informer les candidats retenus.
Hassan : Je ne peux pas encore confirmer qui s'en chargera.
""",

        "resume": (
            "Le recrutement de deux stagiaires a été validé. "
            "Les entretiens sont fixés à mercredi. La sélection "
            "des CV, la préparation des questions et l'information "
            "des candidats retenus sont à réaliser."
        ),

        "decisions": [
            "Recruter deux stagiaires.",
            "Organiser les entretiens mercredi."
        ],

        "actions": [
            action("Sélectionner les CV.",
                   "Amine", "Avant lundi"),

            action("Préparer les questions techniques.",
                   "Hassan"),

            action("Informer les candidats retenus.")
        ]
    },

    # REUNION 006
    {
        "id": "reunion_006",
        "titre": "Maintenance du serveur interne",
        "domaine": "Maintenance informatique",
        "difficulte": "Intermédiaire",

        "transcription": """
Karim : Le serveur interne présente des ralentissements.
Rania : Les utilisateurs signalent surtout des problèmes le matin.
Karim : Je propose un arrêt de maintenance samedi.
Youssef : Cela évitera de perturber les utilisateurs.
Rania : Nous validons la maintenance pour samedi.
Karim : Je réaliserai la sauvegarde complète vendredi soir.
Youssef : Je vérifierai les journaux système avant jeudi.
Rania : Je vais informer les utilisateurs avant vendredi.
Karim : Le remplacement du serveur reste une possibilité, mais rien n'est décidé.
""",

        "resume": (
            "Des ralentissements ont été constatés sur le serveur "
            "interne. Une maintenance est validée pour samedi, "
            "avec une sauvegarde préalable, une analyse des "
            "journaux et une communication aux utilisateurs."
        ),

        "decisions": [
            "Effectuer la maintenance du serveur samedi."
        ],

        "actions": [
            action("Réaliser la sauvegarde complète.",
                   "Karim", "Vendredi soir"),

            action("Vérifier les journaux système.",
                   "Youssef", "Avant jeudi"),

            action("Informer les utilisateurs.",
                   "Rania", "Avant vendredi")
        ]
    },

    # REUNION 007
    {
        "id": "reunion_007",
        "titre": "Gestion d'un incident technique",
        "domaine": "Informatique",
        "difficulte": "Complexe",

        "transcription": """
Mohamed : Plusieurs utilisateurs ne peuvent plus accéder à l'application.
Sara : Le problème est apparu après la dernière mise à jour.
Yassine : Je pense que la base de données est responsable.
Sara : Nous n'avons pas encore de preuve.
Mohamed : Il faut suspendre les nouveaux déploiements.
Yassine : Je propose plutôt de redémarrer immédiatement tous les services.
Sara : Ce serait risqué avant la sauvegarde.
Mohamed : D'accord, nous confirmons la suspension des déploiements.
Mohamed : Aucun redémarrage général ne sera effectué avant le diagnostic.
Yassine : Je vais analyser les journaux avant 15 heures.
Sara : Je préparerai une sauvegarde avant 14 heures.
Mohamed : Il faudra également rédiger un rapport d'incident.
Sara : Nous n'avons pas encore désigné son responsable.
""",

        "resume": (
            "Un incident empêche plusieurs utilisateurs d'accéder "
            "à l'application après une mise à jour. La cause "
            "n'est pas confirmée. Les déploiements sont suspendus "
            "et aucun redémarrage général ne sera effectué "
            "avant le diagnostic."
        ),

        "decisions": [
            "Suspendre les nouveaux déploiements.",
            "Ne pas effectuer de redémarrage général avant le diagnostic."
        ],

        "actions": [
            action("Analyser les journaux.",
                   "Yassine", "Avant 15 heures"),

            action("Préparer une sauvegarde.",
                   "Sara", "Avant 14 heures"),

            action("Rédiger un rapport d'incident.")
        ]
    },

    # REUNION 008
    {
        "id": "reunion_008",
        "titre": "Modification du calendrier du projet",
        "domaine": "Gestion de projet",
        "difficulte": "Complexe",

        "transcription": """
Salma : Nous avions initialement prévu la livraison pour le 10 décembre.
Omar : Les tests de sécurité ne sont pas terminés.
Lina : Il faudrait au moins trois jours supplémentaires.
Salma : Décidons provisoirement de reporter au 13 décembre.
Omar : Le client n'est pas disponible le 13.
Lina : Le 15 décembre serait plus adapté.
Salma : Très bien, décision finale, la livraison aura lieu le 15 décembre.
Salma : La date du 13 décembre est annulée.
Omar : Je terminerai les tests de sécurité avant le 12 décembre.
Lina : Je devais mettre à jour la documentation avant le 11.
Salma : Je te propose plutôt le 14 décembre.
Lina : D'accord, je terminerai la documentation avant le 14 décembre.
Salma : Je contacterai le client aujourd'hui.
""",

        "resume": (
            "En raison de tests de sécurité non terminés et des "
            "disponibilités du client, la livraison est finalement "
            "reportée au 15 décembre. Les anciennes dates ne sont "
            "plus retenues et l'échéance de documentation est modifiée."
        ),

        "decisions": [
            "Fixer la livraison au 15 décembre."
        ],

        "actions": [
            action("Terminer les tests de sécurité.",
                   "Omar", "Avant le 12 décembre"),

            action("Mettre à jour la documentation.",
                   "Lina", "Avant le 14 décembre"),

            action("Contacter le client.",
                   "Salma", "Aujourd'hui")
        ]
    },

    # REUNION 009
    {
        "id": "reunion_009",
        "titre": "Arbitrage budgétaire",
        "domaine": "Finance",
        "difficulte": "Complexe",

        "transcription": """
Hassan : Le budget initial du projet était de 50 000 dirhams.
Nadia : Nous devons réduire les dépenses prévues.
Karim : Je propose un budget de 45 000 dirhams.
Hassan : Cette proposition reste trop élevée.
Nadia : Nous pouvons reporter l'achat des nouveaux équipements.
Karim : Dans ce cas, un budget de 40 000 dirhams serait suffisant.
Hassan : Nous validons définitivement un budget de 40 000 dirhams.
Nadia : Nous validons également le report de l'achat des équipements.
Karim : Je mettrai à jour le tableau budgétaire avant jeudi.
Nadia : Je vais contacter le fournisseur vendredi.
Hassan : Il faudra vérifier les contrats existants.
Karim : Est-ce que nous devons aussi supprimer les formations ?
Hassan : Non, aucune décision n'est prise concernant les formations.
""",

        "resume": (
            "L'équipe a réduit le budget du projet à 40 000 dirhams "
            "et reporté l'achat des équipements. Aucune décision "
            "n'a été prise concernant la suppression des formations."
        ),

        "decisions": [
            "Fixer le budget à 40 000 dirhams.",
            "Reporter l'achat des nouveaux équipements."
        ],

        "actions": [
            action("Mettre à jour le tableau budgétaire.",
                   "Karim", "Avant jeudi"),

            action("Contacter le fournisseur.",
                   "Nadia", "Vendredi"),

            action("Vérifier les contrats existants.")
        ]
    },

    # REUNION 010
    {
        "id": "reunion_010",
        "titre": "Réunion d'information",
        "domaine": "Gestion de projet",
        "difficulte": "Cas particulier",

        "transcription": """
Imane : Cette réunion est uniquement destinée à partager des informations.
Omar : Le projet est actuellement dans sa phase d'analyse.
Lina : Les résultats préliminaires semblent encourageants.
Omar : Nous pourrions envisager une nouvelle interface.
Imane : C'est une possibilité, mais nous ne prenons aucune décision aujourd'hui.
Lina : Le calendrier pourrait également être modifié.
Imane : Ce point reste ouvert à la discussion.
Omar : Aucune nouvelle tâche n'est attribuée pendant cette réunion.
Imane : Merci pour les informations, la réunion est terminée.
""",

        "resume": (
            "La réunion a permis de partager l'état d'avancement "
            "du projet. Une nouvelle interface et une modification "
            "du calendrier ont été évoquées, sans décision "
            "ni attribution de nouvelles tâches."
        ),

        "decisions": [],

        "actions": []
    }
]


def save_corpus():

    for meeting in CORPUS:

        meeting_id = meeting["id"]

        txt_path = RAW_DIR / f"{meeting_id}.txt"
        json_path = REFERENCES_DIR / f"{meeting_id}.json"

        reference = {
            key: value
            for key, value in meeting.items()
            if key != "transcription"
        }

        # Préserver les fichiers déjà relus ou corrigés
        if not txt_path.exists():

            txt_path.write_text(
                meeting["transcription"].strip(),
                encoding="utf-8"
            )

        if not json_path.exists():

            json_path.write_text(
                json.dumps(
                    reference,
                    ensure_ascii=False,
                    indent=4
                ),
                encoding="utf-8"
            )

        print(f"{meeting_id} : OK")

    print("\n" + "=" * 40)
    print("Corpus initialisé.")
    print("Transcriptions :", len(list(RAW_DIR.glob("*.txt"))))
    print("Annotations :", len(list(REFERENCES_DIR.glob("*.json"))))
    print("=" * 40)


if __name__ == "__main__":
    save_corpus()
