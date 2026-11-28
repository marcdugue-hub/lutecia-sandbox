"""Catalogue des 9 offres de LutecIA Consulting (base : 800 € HT / jour, TVA 20 %)."""

VAT_RATE = 0.20

PRODUCTS = [
    {
        "id": 1,
        "category": "Accompagnement",
        "name": "À l'aise IA Bronze",
        "unit_label": "jour",
        "unit_price_ht": 800.0,
        "description": (
            "Un consultant à vos côtés un jour par semaine, pour une équipe de dix personnes au plus. "
            "Idéal pour amorcer une démarche : identification des premiers cas d'usage, prise en main "
            "des outils d'IA générative, règles d'usage et premiers retours d'expérience."
        ),
    },
    {
        "id": 2,
        "category": "Accompagnement",
        "name": "À l'aise IA Gold",
        "unit_label": "jour",
        "unit_price_ht": 800.0,
        "description": (
            "Deux jours de présence par semaine auprès d'une équipe de dix personnes au plus. "
            "Pour structurer un programme : priorisation du portefeuille de cas d'usage, prototypes, "
            "conduite du changement et mesure de la valeur produite."
        ),
    },
    {
        "id": 3,
        "category": "Accompagnement",
        "name": "À l'aise IA Platinium",
        "unit_label": "jour",
        "unit_price_ht": 680.0,
        "description": (
            "Quatre jours par semaine d'accompagnement intensif (équipe de dix personnes au plus), "
            "avec une remise de 15 % sur le tarif journalier. Pour les transformations à fort enjeu : "
            "industrialisation des usages, gouvernance de l'IA et montée en compétence des équipes."
        ),
    },
    {
        "id": 4,
        "category": "Plateforme IA",
        "name": "Veillautomatix (abonnement annuel)",
        "unit_label": "abonnement annuel",
        "unit_price_ht": 10800.0,
        "description": (
            "Plateforme de veille technologique et cybersécurité : sources qualifiées, synthèses "
            "hebdomadaires, alertes sur les vulnérabilités critiques et tableaux de bord par thématique. "
            "Licence annuelle (base 15 jours/an, remise annuelle de 10 % incluse)."
        ),
    },
    {
        "id": 5,
        "category": "Plateforme IA",
        "name": "Absolutelegix (abonnement annuel)",
        "unit_label": "abonnement annuel",
        "unit_price_ht": 14400.0,
        "description": (
            "Plateforme de conformité réglementaire couvrant l'EU AI Act, DORA, NIS2, les exigences "
            "ACPR, ISO 27001 et ISO 9001 : registre des systèmes, cartographie des exigences, plans "
            "d'action, suivi des échéances et préparation des audits. Licence annuelle (base 20 jours/an, "
            "remise annuelle de 10 % incluse)."
        ),
    },
    {
        "id": 6,
        "category": "Formation",
        "name": "Formation Transformation IA — Niveau 1",
        "unit_label": "session",
        "unit_price_ht": 1600.0,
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
        "unit_price_ht": 4000.0,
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
        "unit_price_ht": 8000.0,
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
        "description": (
            "Mission de conseil construite avec vous : audit de conformité, analyse d'impact, "
            "cadrage d'un projet, revue de sécurité ou intervention d'expert. Tarif journalier "
            "standard majoré de 15 %."
        ),
    },
]

PRODUCTS_BY_ID = {p["id"]: p for p in PRODUCTS}
