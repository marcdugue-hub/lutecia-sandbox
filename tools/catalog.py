"""Catalogue des 9 offres de LutecIA Consulting (base : 800 € HT / jour, TVA 20 %).

- Accompagnements « À l'aise IA » : engagement d'un an, calculé sur 45 semaines ouvrées.
- Plateformes : 900 € HT par siège et par an.
- Formations : prix des journées + 18 % de frais de préparation.
"""

VAT_RATE = 0.20
DAY_RATE = 800.0
WORKING_WEEKS = 45
TRAINING_PREP_RATE = 0.18


def _training(days: int) -> float:
    return round(days * DAY_RATE * (1 + TRAINING_PREP_RATE), 2)


PRODUCTS = [
    {
        "id": 1,
        "category": "Accompagnement",
        "name": "À l'aise IA Bronze",
        "unit_label": "an",
        "unit_price_ht": WORKING_WEEKS * 1 * DAY_RATE,                      # 36 000 €
        "undiscounted_price_ht": None,
        "pricing_note": "1 an d'accompagnement : 45 semaines × 1 jour = 45 jours à 800 € HT",
        "description": (
            "Un an d'accompagnement : un consultant à vos côtés un jour par semaine pendant 45 semaines, "
            "pour une équipe de dix personnes au plus. Idéal pour amorcer une démarche : identification "
            "des premiers cas d'usage, prise en main des outils d'IA générative, règles d'usage et premiers "
            "retours d'expérience."
        ),
    },
    {
        "id": 2,
        "category": "Accompagnement",
        "name": "À l'aise IA Gold",
        "unit_label": "an",
        "unit_price_ht": WORKING_WEEKS * 2 * DAY_RATE,                      # 72 000 €
        "undiscounted_price_ht": None,
        "pricing_note": "1 an d'accompagnement : 45 semaines × 2 jours = 90 jours à 800 € HT",
        "description": (
            "Un an d'accompagnement : deux jours de présence par semaine pendant 45 semaines, auprès d'une "
            "équipe de dix personnes au plus. Pour structurer un programme : priorisation du portefeuille de "
            "cas d'usage, prototypes, conduite du changement et mesure de la valeur produite."
        ),
    },
    {
        "id": 3,
        "category": "Accompagnement",
        "name": "À l'aise IA Platinium",
        "unit_label": "an",
        "unit_price_ht": WORKING_WEEKS * 4 * DAY_RATE * 0.85,               # 122 400 €
        "undiscounted_price_ht": WORKING_WEEKS * 4 * DAY_RATE,              # 144 000 €
        "pricing_note": "1 an d'accompagnement : 45 semaines × 4 jours = 180 jours à 680 € HT au lieu de 800 € (remise de 15 %)",
        "description": (
            "Un an d'accompagnement intensif : quatre jours par semaine pendant 45 semaines (équipe de dix "
            "personnes au plus), avec une remise de 15 % sur le tarif journalier. Pour les transformations à "
            "fort enjeu : industrialisation des usages, gouvernance de l'IA et montée en compétence des équipes."
        ),
    },
    {
        "id": 4,
        "category": "Plateforme IA",
        "name": "Veillautomatix (abonnement annuel)",
        "unit_label": "siège / an",
        "unit_price_ht": 900.0,
        "undiscounted_price_ht": None,
        "pricing_note": "900 € HT par siège et par an",
        "description": (
            "Plateforme de veille technologique et cybersécurité : sources qualifiées, synthèses "
            "hebdomadaires, alertes sur les vulnérabilités critiques et tableaux de bord par thématique. "
            "Abonnement annuel facturé par siège utilisateur."
        ),
    },
    {
        "id": 5,
        "category": "Plateforme IA",
        "name": "Absolutelegix (abonnement annuel)",
        "unit_label": "siège / an",
        "unit_price_ht": 900.0,
        "undiscounted_price_ht": None,
        "pricing_note": "900 € HT par siège et par an",
        "description": (
            "Plateforme de conformité réglementaire couvrant l'EU AI Act, DORA, NIS2, les exigences "
            "ACPR, ISO 27001 et ISO 9001 : registre des systèmes, cartographie des exigences, plans "
            "d'action, suivi des échéances et préparation des audits. Abonnement annuel facturé par "
            "siège utilisateur."
        ),
    },
    {
        "id": 6,
        "category": "Formation",
        "name": "Formation Transformation IA — Niveau 1",
        "unit_label": "session",
        "unit_price_ht": _training(2),                                      # 1 888 €
        "undiscounted_price_ht": None,
        "pricing_note": "2 jours de formation (1 600 €) + 18 % de frais de préparation (288 €)",
        "description": (
            "Deux jours pour comprendre ce que l'IA générative sait faire et ne sait pas faire, "
            "adopter les bons réflexes (confidentialité, vérification, propriété intellectuelle) et "
            "repartir avec des usages concrets pour son métier."
        ),
    },
    {
        "id": 7,
        "category": "Formation",
        "name": "Formation Transformation IA — Niveau 2",
        "unit_label": "session",
        "unit_price_ht": _training(5),                                      # 4 720 €
        "undiscounted_price_ht": None,
        "pricing_note": "5 jours de formation (4 000 €) + 18 % de frais de préparation (720 €)",
        "description": (
            "Cinq jours pour concevoir et piloter des cas d'usage : ingénierie des consignes, "
            "assistants spécialisés, évaluation de la qualité, analyse de risques et cadre "
            "réglementaire (EU AI Act, RGPD)."
        ),
    },
    {
        "id": 8,
        "category": "Formation",
        "name": "Formation Transformation IA — Niveau 3",
        "unit_label": "session",
        "unit_price_ht": _training(10),                                     # 9 440 €
        "undiscounted_price_ht": None,
        "pricing_note": "10 jours de formation (8 000 €) + 18 % de frais de préparation (1 440 €)",
        "description": (
            "Dix jours pour les référents IA : architecture des solutions, agents et outils, "
            "gouvernance, sécurité des modèles, conduite d'un programme de transformation et "
            "accompagnement des équipes."
        ),
    },
    {
        "id": 9,
        "category": "Conseil",
        "name": "Prestation Sur Mesure (sur devis)",
        "unit_label": "jour",
        "unit_price_ht": 920.0,
        "undiscounted_price_ht": None,
        "pricing_note": "Tarif journalier standard majoré de 15 %",
        "description": (
            "Mission de conseil construite avec vous : audit de conformité, analyse d'impact, "
            "cadrage d'un projet, revue de sécurité ou intervention d'expert."
        ),
    },
]

PRODUCTS_BY_ID = {p["id"]: p for p in PRODUCTS}
