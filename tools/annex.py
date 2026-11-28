"""Comptes de démonstration (annexe 7 du PRD), insérés en tête de base avec les identifiants 1 à 20.

Pour chaque compte : identité, nombre de commandes, offres privilégiées et scénario support.
"""

# Identifiants produits : 1 Bronze, 2 Gold, 3 Platinium, 4 Veillautomatix, 5 Absolutelegix,
# 6/7/8 Formations niveaux 1/2/3, 9 Sur mesure.
ANNEX_CUSTOMERS = [
    {"company_name": "Groupe Industriel Val de Loire SA", "contact_name": "Claire Vasseur", "job_title": "Directrice de la transformation",
     "email": "c.vasseur@valdeloire-indus.fr", "sector": "Industrie", "city": "Orléans", "orders": 10, "products": [3, 5, 7, 8]},
    {"company_name": "Mutuelle Prévoyance Atlantique", "contact_name": "Henri Delacroix", "job_title": "Directeur conformité et contrôle interne",
     "email": "h.delacroix@mpa-sante.fr", "sector": "Finance & Assurance", "city": "Nantes", "orders": 9, "products": [5, 9]},
    {"company_name": "Transports & Logistique du Rhône", "contact_name": "Sofia Benali", "job_title": "Directrice des opérations",
     "email": "s.benali@tlr-fret.fr", "sector": "Retail & Logistique", "city": "Vénissieux", "orders": 9, "products": [2, 6, 7]},
    {"company_name": "Laboratoires BioArmorique", "contact_name": "Dr Marc Kerjean", "job_title": "Pharmacien responsable",
     "email": "m.kerjean@bioarmorique.fr", "sector": "Santé & Pharma", "city": "Lannion", "orders": 8, "products": [5, 9, 7]},
    {"company_name": "FinTech Hexagone Paiements", "contact_name": "Julien Rocher", "job_title": "CTO",
     "email": "j.rocher@hexagone-pay.io", "sector": "Finance & Assurance", "city": "Paris", "orders": 8, "products": [4, 9, 6]},
    {"company_name": "Aéronautique & Systèmes Occitanie", "contact_name": "Élodie Castex", "job_title": "RSSI",
     "email": "e.castex@aero-occitanie.fr", "sector": "Industrie", "city": "Blagnac", "orders": 8, "products": [5, 9, 2]},
    {"company_name": "Syndicat Mixte Énergie Bretagne", "contact_name": "Yannick Le Goff", "job_title": "Directeur général des services",
     "email": "y.legoff@sme-bretagne.bzh", "sector": "Secteur Public", "city": "Pontivy", "orders": 8, "products": [6, 1]},
    {"company_name": "Éditions Juridiques Saint-Germain", "contact_name": "Camille Moreau-Leduc", "job_title": "Directrice juridique",
     "email": "c.moreau@editions-sg.fr", "sector": "ESN & Tech", "city": "Paris", "orders": 7, "products": [5, 6, 9]},
    {"company_name": "Clinique Privée des Alpes", "contact_name": "Dr Nathalie Perrin", "job_title": "Directrice médicale",
     "email": "n.perrin@clinique-alpes.fr", "sector": "Santé & Pharma", "city": "Annecy", "orders": 7, "products": [6, 7, 1, 5]},
    {"company_name": "Assurances Directes Nord-Pas-de-Calais", "contact_name": "Thomas Vandamme", "job_title": "Directeur des risques",
     "email": "t.vandamme@ad-npdc.fr", "sector": "Finance & Assurance", "city": "Lille", "orders": 7, "products": [5, 9, 6]},
    {"company_name": "Coopérative Agricole Beauce & Perche", "contact_name": "Laurent Thibault", "job_title": "Responsable des systèmes d'information",
     "email": "l.thibault@coop-beauce.fr", "sector": "Industrie", "city": "Châteaudun", "orders": 6, "products": [6, 1, 4]},
    {"company_name": "Studio Digital Lumière Lyon", "contact_name": "Inès Haddad", "job_title": "Directrice associée",
     "email": "i.haddad@lumiere-digital.fr", "sector": "ESN & Tech", "city": "Lyon", "orders": 5, "products": [4, 7]},
    {"company_name": "Chantiers Navals de Méditerranée", "contact_name": "Olivier Fabre", "job_title": "Directeur industriel",
     "email": "o.fabre@cn-mediterranee.fr", "sector": "Industrie", "city": "La Seyne-sur-Mer", "orders": 4, "products": [3, 6]},
    {"company_name": "Banque Régionale du Centre", "contact_name": "Véronique Garnier", "job_title": "Responsable conformité",
     "email": "v.garnier@brc-banque.fr", "sector": "Finance & Assurance", "city": "Tours", "orders": 3, "products": [6, 9]},
    {"company_name": "Mairie de Saint-Malo-les-Bains", "contact_name": "Philippe Cornec", "job_title": "Directeur des systèmes d'information",
     "email": "p.cornec@saintmalo-bains.fr", "sector": "Secteur Public", "city": "Saint-Malo", "orders": 2, "products": [6, 1]},
    {"company_name": "Boulangeries Artisanales de Provence", "contact_name": "Manon Reynaud", "job_title": "Responsable ressources humaines",
     "email": "m.reynaud@boulangeries-provence.fr", "sector": "Retail & Logistique", "city": "Aix-en-Provence", "orders": 1, "products": [6]},
    {"company_name": "Cabinet d'Architecture Haussmann", "contact_name": "Antoine de Saint-Exupéry", "job_title": "Architecte associé",
     "email": "a.saintexupery@archi-haussmann.fr", "sector": "Conseil & Services", "city": "Paris", "orders": 1, "products": [6]},
    {"company_name": "Menuiseries Écologiques du Jura", "contact_name": "Sandrine Vuillemin", "job_title": "Gérante",
     "email": "s.vuillemin@menuiseries-jura.fr", "sector": "Industrie", "city": "Lons-le-Saunier", "orders": 1, "products": [1]},
    {"company_name": "Transport Express Alsace", "contact_name": "Christophe Meyer", "job_title": "Responsable d'exploitation",
     "email": "c.meyer@express-alsace.fr", "sector": "Retail & Logistique", "city": "Colmar", "orders": 1, "products": [6]},
    {"company_name": "Start-up GreenGrid Energy", "contact_name": "Léa Deschamps", "job_title": "Cofondatrice et directrice générale",
     "email": "l.deschamps@greengrid-energy.fr", "sector": "Énergie", "city": "Grenoble", "orders": 1, "products": [1]},
]

# Commandes imposées (indice de commande du client, 0 = la plus ancienne) -> statut
FORCED_ORDER_STATUS = {
    5: {6: "Annulée"},                    # FinTech : annulation Veillautomatix au terme de l'escalade
    9: {5: "Annulée"},                    # Clinique : report budgétaire
    15: {0: "Terminée", 1: "En attente de validation"},
    18: {0: "Annulée"},                   # Menuiseries : annulation avant démarrage
    16: {0: "Terminée"}, 17: {0: "Terminée"}, 19: {0: "Terminée"}, 20: {0: "Terminée"},
}

# Produits imposés pour certaines commandes : {client: {indice_commande: [produits]}}
FORCED_ORDER_PRODUCTS = {
    5: {6: [4]},       # la commande annulée de FinTech est un abonnement Veillautomatix
    13: {2: [3]},      # Platinium au cœur de l'escalade des Chantiers Navals
    15: {0: [6], 1: [1]},
}

# Scénarios support. Chaque ticket : (indice de commande ou None, sentiment, statut, consigne).
# Pour les séries (escalades), l'ordre est chronologique ; « gap_days » espace les tickets.
ANNEX_TICKETS = {
    1: [
        (8, "Positif", "Terminé", "Demande d'organiser les deux sessions de Formation Niveau 3 pour des référents de trois sites, logistique et salles."),
        (9, "Neutre", "Terminé", "Demande de regrouper les factures du trimestre sur un seul bon de commande pour la direction des achats."),
    ],
    2: [
        (7, "Neutre", "Terminé", "Question précise sur la cartographie DORA dans Absolutelegix : registre d'information des prestataires TIC et exigences ACPR."),
        (8, "Inquiet", "Terminé", "Le contrôle interne prépare une revue ACPR ; demande de renfort sur mesure sous trois semaines."),
    ],
    3: [
        (7, "Neutre", "Terminé", "Planification d'une Formation Niveau 1 pour des chefs de quai en horaires décalés."),
        (8, "Positif", "Terminé", "Retour très positif sur l'accompagnement Gold, souhait de prolonger sur un deuxième entrepôt."),
    ],
    4: [
        (4, "Inquiet", "Terminé", "Exigences ISO 27001 sur l'hébergement des données cliniques traitées par la plateforme : localisation, chiffrement, sous-traitants."),
        (5, "Mécontent", "Terminé", "Le registre EU AI Act ne permet pas de qualifier correctement un logiciel d'aide à l'analyse de données cliniques ; ton exigeant et pointilleux."),
        (7, "Neutre", "Terminé", "Demande de certificat et de rapport d'audit pour un questionnaire fournisseur."),
    ],
    5: {  # Escalade churn sur Veillautomatix, 4 tickets dégradés menant à l'annulation
        "arc": True, "gap_days": [0, 12, 9, 6],
        "tickets": [
            (6, "Neutre", "Terminé", "Premier signalement : les alertes de vulnérabilités de Veillautomatix arrivent avec plusieurs jours de retard."),
            (6, "Inquiet", "Terminé", "Le problème persiste, une alerte critique sur une bibliothèque de paiement a été manquée ; demande un engagement de délai."),
            (6, "Mécontent", "Terminé", "Relance agacée : aucune amélioration constatée, l'équipe sécurité doublonne la veille à la main ; évoque la résiliation."),
            (6, "Critique", "Terminé", "Demande formelle d'annulation de l'abonnement Veillautomatix et de remboursement au prorata ; le support acte l'annulation."),
        ],
    },
    6: {  # Escalade NIS2, dernier ticket critique en cours
        "arc": True, "gap_days": [0, 10, 5],
        "tickets": [
            (7, "Inquiet", "Terminé", "La mise à jour du référentiel NIS2 (mesures de gestion des risques) annoncée n'apparaît pas dans Absolutelegix."),
            (7, "Mécontent", "Terminé", "Toujours pas de mise à jour du référentiel NIS2 alors qu'un audit interne approche ; la réponse précédente était vague."),
            (7, "Critique", "En cours", "L'audit est dans dix jours, le référentiel NIS2 n'est toujours pas à jour ; menace de remonter à la direction générale et demande d'un interlocuteur dédié."),
        ],
    },
    7: [
        (6, "Neutre", "Terminé", "Question sur le dépôt de la facture dans Chorus Pro et le numéro d'engagement juridique pour la commande publique."),
        (7, "Positif", "Terminé", "Remerciements après la Formation Niveau 1 des agents ; demande des attestations de formation."),
    ],
    8: [
        (3, "Neutre", "Terminé", "Question fonctionnelle pointue : comment lier une exigence de l'EU AI Act à plusieurs systèmes dans le registre Absolutelegix."),
        (4, "Neutre", "Terminé", "Export du plan d'action conformité vers un tableur avec les responsables et échéances."),
        (5, "Inquiet", "Terminé", "Différence d'interprétation entre deux fiches d'Absolutelegix sur les obligations des déployeurs de systèmes à haut risque."),
        (6, "Neutre", "En attente", "Demande d'ajout de cinq utilisateurs supplémentaires avec des droits en lecture seule."),
    ],
    9: [
        (5, "Neutre", "Terminé", "Annulation de la commande : le budget formation est reporté à l'exercice suivant après arbitrage de la direction ; ton courtois."),
    ],
    10: [
        (3, "Positif", "Terminé", "Retour satisfait sur la mise en place d'Absolutelegix."),
        (None, "Inquiet", "Nouveau", "Demande urgente de devis pour une prestation sur mesure : audit de conformité DORA avant une échéance réglementaire proche."),
    ],
    11: [
        (4, "Positif", "Terminé", "Simple question pratique sur les dates de la prochaine session de formation, ton cordial."),
    ],
    12: [
        (4, "Neutre", "En attente", "Problème de connexion SSO à Veillautomatix pour deux collaborateurs inscrits à la Formation Niveau 2 ; le support demande des captures et l'identifiant du tenant."),
    ],
    13: {  # Escalade sur le planning du Platinium
        "arc": True, "gap_days": [0, 8, 7, 11],
        "tickets": [
            (2, "Neutre", "Terminé", "Demande de confirmation du planning de l'accompagnement Platinium (présence quatre jours par semaine)."),
            (2, "Inquiet", "Terminé", "Deux jours d'intervention annulés au dernier moment sans solution de remplacement."),
            (2, "Mécontent", "Terminé", "Le planning glisse encore, l'équipe projet est mobilisée pour rien ; demande un plan de rattrapage écrit."),
            (2, "Positif", "Terminé", "Le plan de rattrapage proposé convient, remerciements mesurés."),
        ],
    },
    14: [
        (None, "Neutre", "Terminé", "Question avant-vente sur le périmètre ACPR et DORA couvert par Absolutelegix (registre des prestataires TIC, tests de résilience)."),
        (None, "Neutre", "Terminé", "Seconde question avant-vente : possibilité d'un essai et d'un accompagnement sur mesure à la mise en place."),
    ],
    15: [
        (1, "Neutre", "En cours", "Demande où en est la validation de la seconde commande (À l'aise IA Bronze), le service achats attend un retour."),
    ],
    16: [
        (0, "Positif", "Terminé", "Demande de convocation pour la Formation Niveau 1 et question sur l'accessibilité de la salle."),
    ],
    17: [
        (0, "Neutre", "Terminé", "Demande d'information sur la facturation : facture au nom de la SELARL, mention du numéro de TVA intracommunautaire."),
    ],
    18: [
        (0, "Inquiet", "Terminé", "Annulation de la commande avant démarrage : l'entreprise vient de perdre un gros chantier et gèle ses dépenses."),
    ],
    19: [
        (0, "Neutre", "Terminé sans réponse", "Le client ne trouve pas le lien de connexion à la classe virtuelle, puis écrit lui-même qu'il l'a retrouvé dans ses courriers indésirables."),
    ],
    20: [
        (0, "Positif", "Terminé", "Message de remerciement après l'accompagnement À l'aise IA Bronze, l'équipe utilise désormais l'IA au quotidien."),
    ],
}
