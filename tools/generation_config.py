"""Paramètres partagés de la génération des données textuelles.

Les lots de clients sont décrits ici une fois pour toutes : le même découpage
sert aux sous-agents utilisés pour produire le corpus livré dans `data/corpus/`
et au script `generate_data.py` (régénération via l'API).
"""

SECTORS = [
    "Industrie",
    "Finance & Assurance",
    "Santé & Pharma",
    "ESN & Tech",
    "Retail & Logistique",
    "Secteur Public",
    "Énergie",
    "Conseil & Services",
]

# (thème, secteurs autorisés, zone géographique, lettres initiales suggérées)
CUSTOMER_BATCHES = [
    ("PME industrielles (mécanique, décolletage, plasturgie)", ["Industrie"], "Auvergne-Rhône-Alpes", "B, G, R"),
    ("Sous-traitants aéronautiques, spatiaux et mécanique de précision", ["Industrie"], "Occitanie et Nouvelle-Aquitaine", "C, F, L"),
    ("Agroalimentaire, coopératives agricoles et laiteries", ["Industrie"], "Bretagne, Normandie et Pays de la Loire", "K, L, H"),
    ("Métallurgie, verrerie, chimie et papeteries", ["Industrie"], "Grand Est et Hauts-de-France", "W, S, D"),
    ("ETI du BTP, travaux publics et matériaux de construction", ["Industrie"], "toute la France métropolitaine", "P, M, T"),
    ("Cabinets de courtage, agents généraux, mutuelles et institutions de prévoyance", ["Finance & Assurance"], "toute la France", "A, V, N"),
    ("Banques régionales, sociétés de gestion d'actifs, fintechs de paiement", ["Finance & Assurance"], "Île-de-France, Lyon, Lille, Nantes", "J, E, C"),
    ("Sociétés de crédit, affacturage, caisses de retraite, assureurs spécialisés", ["Finance & Assurance"], "toute la France", "O, Q, R, T"),
    ("Éditeurs de logiciels SaaS B2B (RH, juridique, logistique, santé, BTP)", ["ESN & Tech"], "Paris, Lyon, Bordeaux, Montpellier, Rennes", "Z, Y, M, B"),
    ("ESN régionales, intégrateurs, infogéreurs et cabinets de cybersécurité", ["ESN & Tech"], "toute la France", "D, G, P"),
    ("Agences web, studios de jeu vidéo, médias et éditeurs de presse en ligne", ["ESN & Tech", "Conseil & Services"], "Lyon, Lille, Nantes, Montpellier, Angoulême, Paris", "S, F, H"),
    ("Cliniques, polycliniques, hôpitaux privés et groupes d'EHPAD", ["Santé & Pharma"], "toute la France, y compris La Réunion", "C, B, N"),
    ("Laboratoires pharmaceutiques, biotech, medtech et CRO", ["Santé & Pharma"], "Alsace, Lyon, Paris-Saclay, Montpellier, Toulouse", "E, L, V"),
    ("Laboratoires d'analyses, centres d'imagerie, réseaux de pharmacies, distributeurs de matériel médical", ["Santé & Pharma"], "toute la France", "A, M, R"),
    ("Communes, communautés de communes et d'agglomération", ["Secteur Public"], "toute la France, y compris Antilles et La Réunion", "G, T, L"),
    ("Syndicats mixtes, offices publics de l'habitat, SDIS, CCI, établissements publics", ["Secteur Public"], "toute la France", "B, P, J"),
    ("Universités, écoles d'ingénieurs, CFA, centres de recherche publics", ["Secteur Public"], "toute la France", "H, D, F"),
    ("Transport routier de marchandises et logistique contractuelle", ["Retail & Logistique"], "axe Lille-Paris-Lyon-Marseille et Grand Ouest", "V, C, G"),
    ("Transport maritime, ports, logistique fluviale et transitaires", ["Retail & Logistique"], "Le Havre, Marseille-Fos, Saint-Nazaire, Dunkerque, La Rochelle, Bordeaux", "M, K, S"),
    ("Enseignes de distribution régionales, coopératives de commerçants, e-commerçants", ["Retail & Logistique"], "toute la France", "L, A, R"),
    ("Grossistes, centrales d'achat, négoce de matériaux et distribution professionnelle", ["Retail & Logistique"], "toute la France", "N, P, B"),
    ("Hôtellerie, tourisme, groupes de restauration et loisirs", ["Retail & Logistique", "Conseil & Services"], "littoraux, montagne, Corse, grandes villes", "C, O, F"),
    ("Producteurs d'énergies renouvelables, régies d'électricité, installateurs", ["Énergie"], "toute la France", "E, T, M"),
    ("Réseaux de chaleur, efficacité énergétique, hydrogène, stockage, gaz", ["Énergie"], "toute la France", "R, D, H"),
    ("Cabinets d'avocats, études notariales, experts-comptables, commissaires aux comptes", ["Conseil & Services"], "toute la France", "G, L, S"),
    ("Cabinets RH, agences d'intérim, organismes de formation, conseil en management", ["Conseil & Services"], "toute la France", "B, V, P"),
    ("Architecture, ingénierie, bureaux d'études et géomètres-experts", ["Conseil & Services", "Industrie"], "toute la France", "M, C, J"),
    ("PME et ETI tous secteurs (sous-traitance, services, négoce, industrie légère)", ["Industrie", "Conseil & Services", "Retail & Logistique"], "Centre-Val de Loire, Bourgogne et Franche-Comté", "I, U, E, O"),
    ("Entreprises régionales tous secteurs (santé, énergie, services, distribution)", ["Santé & Pharma", "Énergie", "Conseil & Services", "Retail & Logistique"], "Poitou-Charentes, Limousin, Périgord et Pays basque", "Y, Q, X, J"),
    ("Économie sociale et solidaire : associations gestionnaires, fondations, SCOP, mutuelles de santé", ["Conseil & Services", "Santé & Pharma", "Secteur Public"], "toute la France", "A, T, N"),
]

CUSTOMERS_PER_BATCH = 50

# Équipe support de LutecIA Consulting (signatures des réponses)
SUPPORT_TEAM = [
    "Aurélie Gauthier",
    "Karim Bensaïd",
    "Mathilde Roux-Ferrand",
    "Yohann Le Bihan",
    "Pauline Nguyen",
    "Sébastien Marchetti",
    "Céline Aubertin",
]
