# LutecIA Sandbox

**Le système d'information complet d'une entreprise fictive, pour apprendre à travailler avec des données réalistes, des API et des agents IA.**

LutecIA Consulting SARL est un cabinet imaginaire de conseil et de formation en transformation IA, cybersécurité et conformité réglementaire. Ce dépôt fournit son SI « léger » : une vitrine B2B avec panier, un espace client, un service client, un back-office (commandes, clients, tickets, tableau de bord) et une base SQLite peuplée de données crédibles.

Le projet sert de bac à sable aux stagiaires, profils métier comme développeurs, pour :

1. explorer des données réalistes en SQL ou via l'API REST ;
2. développer et brancher des **serveurs MCP** (Model Context Protocol) ou des **agents IA** : qualification et réponse aux tickets, détection du risque de départ d'un client, analyse de l'activité commerciale…

> **Usage pédagogique uniquement.** L'application n'a aucune authentification réelle (connexion par simple e-mail, back-office ouvert). Ne l'exposez jamais sur internet.

---

## Démarrage rapide

Prérequis : Python 3.11 ou plus récent. **Rien d'autre** : pas d'Apache, de Nginx, de WAMP ni de Laragon. Le serveur web est fourni par Python (`uvicorn`, installé par `requirements.txt`).

**macOS / Linux**

```bash
git clone https://github.com/marcdugue-hub/lutecia-sandbox.git
cd lutecia-sandbox
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/seed.py
python -m uvicorn backend.app.main:app --reload
```

**Windows** (invite de commandes `cmd`)

```bat
git clone https://github.com/marcdugue-hub/lutecia-sandbox.git
cd lutecia-sandbox
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python tools\seed.py
python -m uvicorn backend.app.main:app --reload
```

Sous PowerShell, l'activation se fait avec `.venv\Scripts\Activate.ps1` ; si PowerShell la refuse (« l'exécution de scripts est désactivée »), lancez d'abord `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, ou utilisez `cmd`.

Une fois l'environnement activé, l'invite commence par `(.venv)` : si ce préfixe n'apparaît pas, l'activation a échoué et les paquets s'installeraient dans le Python du système.

Ce que fait chaque étape :

- `venv` puis `activate` : crée et active un environnement Python isolé, propre au projet ;
- `pip install` : installe FastAPI, le serveur web `uvicorn` et leurs dépendances ;
- `seed.py` : recale les dates de la base sur aujourd'hui (facultatif, voir plus bas) ;
- `uvicorn` : **démarre le serveur web**. Il affiche `Uvicorn running on http://127.0.0.1:8000` puis reste au premier plan : c'est normal, laissez ce terminal ouvert tant que vous utilisez le site, et arrêtez-le avec `Ctrl+C`.

Toutes les commandes passent par `python -m …` : c'est toujours le Python de l'environnement virtuel `.venv` qui est utilisé, même si d'autres installations (Anaconda, Homebrew, python.org) fournissent leurs propres `pip` ou `uvicorn`. Dans un nouveau terminal, réactivez l'environnement (`source .venv/bin/activate`, ou `.venv\Scripts\activate` sous Windows) avant de relancer le serveur.

Puis ouvrez, dans votre navigateur :

- **le site** : <http://127.0.0.1:8000>
- **la documentation interactive de l'API (Swagger)** : <http://127.0.0.1:8000/docs>

Avec `make` : `make install`, `make seed`, `make run`.

La base `data/lutecia.db` est fournie dans le dépôt : le site fonctionne même sans relancer `seed.py`. Mais les dates y sont figées au jour de sa création ; relancer `python tools/seed.py` les recale sur la date du jour pour que le tableau de bord (six derniers mois) reste alimenté. Le contenu (clients, commandes, textes des échanges) est identique à chaque exécution.

Tout fonctionne hors ligne : les polices et les bibliothèques JavaScript sont incluses.

### En cas de problème au lancement

- **`ModuleNotFoundError` ou `ImportError` au démarrage du serveur** (par exemple `No module named 'fastapi'`) : le serveur tourne avec un autre Python que celui de `.venv`. Vérifiez avec `which python` (le chemin doit se terminer par `.venv/bin/python`), réactivez l'environnement, puis relancez avec `python -m uvicorn …` plutôt que `uvicorn …`. Avec Anaconda, `conda deactivate` avant `source .venv/bin/activate` évite les mélanges.
- **`address already in use`** : le port 8000 est déjà pris (une autre instance tourne ?). Arrêtez-la ou ajoutez `--port 8001`.
- **Windows : `'source' n'est pas reconnu en tant que commande interne`** : `source` est une commande macOS / Linux. Sous Windows, activez avec `.venv\Scripts\activate`.
- **`ZoneInfoNotFoundError: 'No time zone found with key Europe/Paris'`** : le paquet `tzdata` manque (Python sous Windows n'embarque pas les fuseaux horaires). Il fait partie de `requirements.txt` : activez l'environnement et relancez `python -m pip install -r requirements.txt`.
- **`seed.py: error: unrecognized arguments`** : sous Windows, `#` n'introduit pas de commentaire dans `cmd`. Ne recopiez que la commande, sans ce qui suit.
- **Le site ne s'affiche pas sur <http://127.0.0.1:8000>** : vérifiez que le terminal où tourne `uvicorn` est toujours ouvert et affiche `Application startup complete`. Aucun autre serveur web n'est nécessaire ; un Laragon, WAMP ou XAMPP déjà lancé ne gêne pas, il écoute sur le port 80 et non sur le 8000.

---

## Ce que contient l'application

### Vitrine client

| Onglet | Fonction |
|---|---|
| Catalogue | Les 9 offres, prix HT et TTC, sélecteur de quantité, ajout au panier |
| Commande | Panier modifiable, calcul HT / TVA 20 % / TTC, confirmation (sans paiement) : la commande est créée « En attente de validation » |
| Mon compte | Profil et historique des commandes (visible une fois connecté) |
| Service client | Formulaire de message lié ou non à une commande. **Un compte est nécessaire** : le message crée un ticket « Nouveau » |

**Connexion** : par adresse e-mail seule, sans mot de passe. **Créer un compte** : nom de l'entreprise, nom du contact et e-mail, sans validation.

### Back-office

Accessible par le bouton **Connexion Backoffice** (sans authentification), avec un bouton **Déconnexion** pour revenir à la vitrine.

| Onglet | Fonction |
|---|---|
| Commandes en cours | Tableau filtrable par statut, recherche, changement de statut |
| Clients | Liste paginée et recherchable, fiche détaillée : coordonnées, commandes, historique complet des tickets et des messages |
| Support / Tickets | Filtres par statut et par état de réponse, vue conversationnelle, changement de statut, réponse du support |
| Dashboard | Six derniers mois : chiffre d'affaires HT / TTC, commandes, panier moyen, taux d'annulation, ventilation mensuelle, par catégorie et par produit |

### Catalogue

Base tarifaire : 800 € HT par jour, TVA 20 %. Les accompagnements « À l'aise IA » sont des engagements d'un an, calculés sur 45 semaines ouvrées.

| # | Catégorie | Offre | Calcul | Prix HT |
|---|---|---|---|---|
| 1 | Accompagnement | À l'aise IA Bronze, 1 an | 45 semaines × 1 jour × 800 € | 36 000 € / an |
| 2 | Accompagnement | À l'aise IA Gold, 1 an | 45 semaines × 2 jours × 800 € | 72 000 € / an |
| 3 | Accompagnement | À l'aise IA Platinium, 1 an | 45 semaines × 4 jours × 680 € (remise de 15 %) | 122 400 € / an au lieu de 144 000 € |
| 4 | Plateforme IA | Veillautomatix, veille techno et cyber | par siège utilisateur | 900 € / siège / an |
| 5 | Plateforme IA | Absolutelegix, conformité EU AI Act, DORA, NIS2, ACPR, ISO 27001 / 9001 | par siège utilisateur | 900 € / siège / an |
| 6 | Formation | Formation Transformation IA, niveau 1 (2 jours) | 1 600 € + 18 % de frais de préparation | 1 888 € / session |
| 7 | Formation | Formation Transformation IA, niveau 2 (5 jours) | 4 000 € + 18 % de frais de préparation | 4 720 € / session |
| 8 | Formation | Formation Transformation IA, niveau 3 (10 jours) | 8 000 € + 18 % de frais de préparation | 9 440 € / session |
| 9 | Conseil | Prestation sur mesure | tarif journalier + 15 % | 920 € / jour |

Dans les données, les sociétés commerciales (SA, SAS, SASU, SARL) ont souscrit de 1 à 12 sièges sur les plateformes, les autres organisations de 1 à 3.

---

## Les données

| Table | Volume | Remarques |
|---|---|---|
| `customers` | 1 364 comptes | 1 214 clients ayant commandé, 150 comptes sans commande (prospects ayant écrit au service client) |
| `products` | 9 | le catalogue ci-dessus |
| `orders` | 2 233 | sur 12 mois, plus denses sur les 6 derniers ; ~65 % terminées, 15 % en cours de livraison, 8 % validées, 5 % en attente, 7 % annulées |
| `order_items` | ~2 900 | 1 à 3 lignes par commande |
| `support_tickets` | 2 000 | ~88 % terminés avec réponse, ~4 % terminés sans réponse, ~8 % ouverts |
| `ticket_messages` | ~4 300 | fils de discussion client / support |

Répartition des commandes par client : 643 clients à 1 commande, 340 à 2, 121 à 3, 55 à 4, 28 à 5, 13 à 6, 7 à 7, 4 à 8, 2 à 9 et un client « grand compte » à 10 commandes. Toute commande annulée a un ticket qui explique l'annulation, et une quinzaine de clients présentent une **escalade** sur 3 à 5 tickets successifs dont l'humeur se dégrade.

Chaque ticket porte un champ `sentiment` (Positif, Neutre, Inquiet, Mécontent, Critique) : c'est une métadonnée interne, utile pour évaluer un agent qui doit qualifier les messages.

Un ticket est dit **répondu** quand le dernier message du fil vient du support.

### Comptes de démonstration

Connectez-vous avec l'un de ces e-mails pour tester un scénario précis :

| E-mail | Société | Scénario |
|---|---|---|
| `c.vasseur@valdeloire-indus.fr` | Groupe Industriel Val de Loire SA | Client « grand compte », 10 commandes |
| `h.delacroix@mpa-sante.fr` | Mutuelle Prévoyance Atlantique | Conformité DORA / ACPR, 9 commandes |
| `s.benali@tlr-fret.fr` | Transports & Logistique du Rhône | Accompagnement Gold récurrent et formations |
| `m.kerjean@bioarmorique.fr` | Laboratoires BioArmorique | Client exigeant (ISO 27001, EU AI Act) |
| `j.rocher@hexagone-pay.io` | FinTech Hexagone Paiements | **Risque de départ** : 4 tickets de plus en plus tendus, puis annulation de Veillautomatix |
| `e.castex@aero-occitanie.fr` | Aéronautique & Systèmes Occitanie | **Escalade NIS2** : ticket critique en cours |
| `y.legoff@sme-bretagne.bzh` | Syndicat Mixte Énergie Bretagne | Commande publique (Chorus Pro) |
| `c.moreau@editions-sg.fr` | Éditions Juridiques Saint-Germain | Utilisatrice intensive d'Absolutelegix |
| `n.perrin@clinique-alpes.fr` | Clinique Privée des Alpes | Commande annulée pour report budgétaire |
| `t.vandamme@ad-npdc.fr` | Assurances Directes Nord-Pas-de-Calais | Demande de devis urgente non répondue |
| `l.thibault@coop-beauce.fr` | Coopérative Agricole Beauce & Perche | Parcours standard sans incident |
| `i.haddad@lumiere-digital.fr` | Studio Digital Lumière Lyon | Ticket en attente d'un retour client |
| `o.fabre@cn-mediterranee.fr` | Chantiers Navals de Méditerranée | Escalade sur le planning d'un Platinium |
| `v.garnier@brc-banque.fr` | Banque Régionale du Centre | Questions avant-vente ACPR / DORA |
| `p.cornec@saintmalo-bains.fr` | Mairie de Saint-Malo-les-Bains | Seconde commande en attente de validation |
| `m.reynaud@boulangeries-provence.fr` | Boulangeries Artisanales de Provence | Client à commande unique |
| `a.saintexupery@archi-haussmann.fr` | Cabinet d'Architecture Haussmann | Question de facturation |
| `s.vuillemin@menuiseries-jura.fr` | Menuiseries Écologiques du Jura | Annulation avant démarrage |
| `c.meyer@express-alsace.fr` | Transport Express Alsace | Ticket clos sans réponse (résolu par le client) |
| `l.deschamps@greengrid-energy.fr` | Start-up GreenGrid Energy | Client satisfait |

### Accès direct en SQL

```bash
sqlite3 data/lutecia.db
```

```sql
-- Les 10 clients qui génèrent le plus de chiffre d'affaires
SELECT c.company_name, COUNT(o.id) AS commandes, ROUND(SUM(o.total_ht)) AS ca_ht
FROM customers c JOIN orders o ON o.customer_id = c.id
WHERE o.status <> 'Annulée'
GROUP BY c.id ORDER BY ca_ht DESC LIMIT 10;

-- Tickets ouverts dont le dernier message vient du client
SELECT t.ticket_number, t.subject, t.sentiment
FROM support_tickets t
WHERE t.status <> 'Terminé'
  AND (SELECT sender_type FROM ticket_messages m WHERE m.ticket_id = t.id
       ORDER BY m.created_at DESC, m.id DESC LIMIT 1) = 'client';
```

Le schéma complet est dans [`backend/schema.sql`](backend/schema.sql).

---

## API REST

Toutes les routes sont décrites et testables sur `/docs` (OpenAPI : `/openapi.json`).

**Vitrine et authentification**

| Méthode | Route | Rôle |
|---|---|---|
| GET | `/api/products` | Catalogue |
| POST | `/api/auth/login` | Connexion par e-mail |
| POST | `/api/auth/register` | Création de compte |
| GET | `/api/customers/{id}/orders` | Commandes d'un client |
| POST | `/api/orders` | Création d'une commande |
| POST | `/api/tickets` | Création d'un ticket (compte requis) |

**Back-office**

| Méthode | Route | Rôle |
|---|---|---|
| GET | `/api/admin/orders` | Commandes (filtres `status`, `customer_id`, `search`, pagination) |
| PATCH | `/api/admin/orders/{id}/status` | Changement de statut d'une commande |
| GET | `/api/admin/customers` | Clients (recherche, tri, pagination) |
| GET | `/api/admin/customers/{id}` | Fiche complète : profil, commandes, tickets et messages |
| GET | `/api/admin/tickets` | Tickets (filtres `status`, `unanswered_only`, `sentiment`, `search`…) |
| GET | `/api/admin/tickets/{id}` | Ticket et fil de messages |
| POST | `/api/admin/tickets/{id}/reply` | Réponse du support (changement de statut facultatif) |
| PATCH | `/api/admin/tickets/{id}/status` | Changement de statut d'un ticket |
| GET | `/api/admin/dashboard` | Agrégats des 6 derniers mois (paramètre `months`) |

Exemple :

```bash
curl -s "http://127.0.0.1:8000/api/admin/tickets?unanswered_only=true&page_size=5"
```

---

## Architecture

```
backend/
  schema.sql            schéma SQLite
  app/
    main.py             application FastAPI (API + fichiers du front)
    config.py           configuration par variables d'environnement
    db.py, queries.py   accès SQLite (module standard sqlite3, SQL explicite)
    schemas.py          modèles Pydantic des requêtes et réponses
    routers/            shop.py (vitrine), admin.py (back-office), dashboard.py
frontend/
  index.html            application monopage (Alpine.js + Chart.js)
  js/config.js          adresse de l'API utilisée par le front
  js/api.js, js/app.js  client REST et logique de l'interface
  css/, fonts/, vendor/ styles, polices et bibliothèques locales
data/
  lutecia.db            base prête à l'emploi
  corpus/               textes générés : customers.json, tickets_corpus.json
tools/                  génération et chargement des données (voir ci-dessous)
```

Le front ne parle au serveur qu'à travers l'API REST JSON (`/api/...`).

**Configuration** (variables d'environnement, toutes facultatives) :

| Variable | Défaut | Rôle |
|---|---|---|
| `LUTECIA_DB_PATH` | `data/lutecia.db` | Chemin de la base SQLite |
| `LUTECIA_FRONTEND_DIR` | `frontend` | Dossier du front servi par FastAPI ; vide pour ne servir que l'API |
| `LUTECIA_CORS_ORIGINS` | (aucune) | Origines autorisées à appeler l'API depuis un navigateur, séparées par des virgules |

Côté front, `frontend/js/config.js` définit `apiBaseUrl` (vide : même serveur que la page).

---

## Comment les données ont été produites

Pour éviter une base qui « sent » la génération automatique (« Client 1 », phrases recopiées), la production est en deux temps.

1. **Textes rédigés par un modèle léger** (Claude Haiku), par lots :
   - 30 lots de 50 fiches clients, chacun avec un thème sectoriel et une région (PME industrielles d'Auvergne-Rhône-Alpes, mutuelles, éditeurs SaaS, collectivités, logistique maritime…), puis dédoublonnage ;
   - 41 lots d'environ 50 fils de discussion, chacun décrit par une fiche : client, commande, humeur, statut, thème, registre d'écriture, délais entre messages.

   Les consignes sont dans [`tools/prompts/`](tools/prompts) ; chaque lot est contrôlé par [`tools/validate_batch.py`](tools/validate_batch.py) (doublons, dates absolues, formules creuses, séquence des messages).

2. **Chargement déterministe** : [`tools/plan.py`](tools/plan.py) applique les contraintes chiffrées (répartition des commandes, statuts, volumes de tickets, scénarios de démonstration) avec une graine fixe, et [`tools/seed.py`](tools/seed.py) écrit la base en exprimant toutes les dates par rapport au jour d'exécution.

Pour tout régénérer avec votre propre clé d'API (facultatif) :

```bash
pip install -r requirements-generation.txt
python3 tools/generate_data.py customers && python3 tools/merge_customers.py
python3 tools/export_ticket_batches.py
python3 tools/generate_data.py tickets && python3 tools/merge_tickets.py
python3 tools/seed.py
```

---

## Licence

Le code est publié sous **licence Apache 2.0** (voir [`LICENSE`](LICENSE)).

Le logo et la marque **« Le sens de l'IA »** (`frontend/img/marque/`) sont la propriété exclusive de Marc Dugué et **ne sont pas couverts par la licence Apache 2.0** : voir [`NOTICE`](NOTICE). Les polices sont sous licence SIL Open Font License 1.1, Alpine.js et Chart.js sous licence MIT.

LutecIA Consulting, ses clients, ses commandes et ses échanges sont entièrement fictifs.

---

Créé par **Marc Dugué**, du *Sens de l'IA* · [LinkedIn](https://www.linkedin.com/in/marcdugue/) · [GitHub](https://github.com/marcdugue-hub)
