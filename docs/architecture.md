# Architecture de LutecIA Sandbox

Ce document décrit l'organisation technique du projet : composants, flux de données, organisation du code et chaîne de production des données. Le modèle de données est détaillé dans [`schema-base-de-donnees.md`](schema-base-de-donnees.md).

---

## 1. Vue d'ensemble

LutecIA Sandbox est une application web monolithique volontairement simple, pensée pour un usage pédagogique hors ligne :

- un **serveur unique FastAPI** qui expose l'API REST JSON (`/api/...`) **et** sert les fichiers statiques du front ;
- un **front monopage** (Alpine.js + Chart.js, sans étape de build) qui ne communique avec le serveur que par l'API ;
- une **base SQLite** fichier (`data/lutecia.db`), accédée avec le module standard `sqlite3` et du SQL explicite (pas d'ORM) ;
- une **chaîne d'outils** (`tools/`) qui produit le corpus textuel puis construit la base de façon déterministe.

Aucune authentification réelle, aucun service externe à l'exécution, aucun conteneur : `python -m pip install` puis `python -m uvicorn` suffisent.

```mermaid
flowchart LR
    subgraph Navigateur
        UI["Front monopage<br/>index.html · Alpine.js · Chart.js"]
    end

    subgraph Serveur["Serveur FastAPI (uvicorn, port 8000)"]
        STATIC["StaticFiles<br/>montage sur /"]
        SHOP["routers/shop.py<br/>/api/products, /api/auth, /api/orders, /api/tickets"]
        ADMIN["routers/admin.py<br/>/api/admin/orders, customers, tickets"]
        DASH["routers/dashboard.py<br/>/api/admin/dashboard"]
        Q["queries.py · db.py<br/>SQL partagé, connexion par requête"]
    end

    DB[("SQLite<br/>data/lutecia.db")]

    subgraph Externes["Clients tiers (exercices)"]
        MCP["Serveurs MCP / agents IA"]
        CURL["curl, Swagger /docs, scripts"]
        SQL["sqlite3 en direct"]
    end

    UI -- "HTML, CSS, JS, polices" --> STATIC
    UI -- "fetch JSON" --> SHOP & ADMIN & DASH
    SHOP & ADMIN & DASH --> Q --> DB
    MCP & CURL -- "HTTP JSON" --> SHOP & ADMIN & DASH
    SQL --> DB
```

Les stagiaires peuvent se brancher à deux niveaux : **l'API REST** (documentée par OpenAPI sur `/docs`) ou **directement la base SQLite**.

---

## 2. Arborescence

```
LutecIA/
├── backend/
│   ├── schema.sql              DDL SQLite (tables, contraintes, index)
│   └── app/
│       ├── main.py             création de l'app FastAPI, CORS, routeurs, montage du front
│       ├── config.py           configuration par variables d'environnement, taux de TVA
│       ├── db.py               dépendance get_db (connexion par requête), horloge Europe/Paris
│       ├── queries.py          SQL partagé : sélection des tickets, lignes de commande, numérotation
│       ├── schemas.py          modèles Pydantic (requêtes et réponses)
│       └── routers/
│           ├── shop.py         vitrine : catalogue, connexion, inscription, commandes, tickets
│           ├── admin.py        back-office : commandes, clients, tickets, réponses
│           └── dashboard.py    agrégats des N derniers mois
├── frontend/
│   ├── index.html              application monopage (vitrine + back-office)
│   ├── js/config.js            apiBaseUrl (vide = même origine)
│   ├── js/api.js               client REST minimal (fetch)
│   ├── js/app.js               état et logique de l'interface (Alpine.js)
│   ├── css/app.css             styles
│   ├── fonts/, img/            polices locales (OFL), favicon, logo de marque
│   └── vendor/                 alpine.min.js, chart.umd.min.js (embarqués, hors ligne)
├── data/
│   ├── lutecia.db              base prête à l'emploi
│   └── corpus/                 textes générés : customers.json, tickets_corpus.json
├── tools/                      génération du corpus et construction de la base (§ 6)
├── docs/                       cette documentation
├── Makefile                    install, seed, run, check
├── requirements.txt            dépendances d'exécution (FastAPI, uvicorn, Pydantic)
└── requirements-generation.txt dépendance facultative (SDK Anthropic) pour régénérer le corpus
```

`build/` (fichiers intermédiaires de génération) et `marque-sens-de-lia/` (kit de marque) sont ignorés par Git.

---

## 3. Back-end

### 3.1 Application (`main.py`)

- Crée l'instance `FastAPI` (titre, description, version) : OpenAPI est exposé sur `/openapi.json`, Swagger sur `/docs`.
- Ajoute le middleware CORS **uniquement** si `LUTECIA_CORS_ORIGINS` est défini.
- Inclut les trois routeurs, puis une route `/api/health`.
- Monte en dernier `StaticFiles(html=True)` sur `/` pour servir le front : les routes `/api/...`, déclarées avant, restent prioritaires.

### 3.2 Configuration (`config.py`)

| Variable | Défaut | Rôle |
|---|---|---|
| `LUTECIA_DB_PATH` | `data/lutecia.db` | Chemin de la base |
| `LUTECIA_FRONTEND_DIR` | `frontend` | Dossier servi sur `/` ; chaîne vide pour une API seule |
| `LUTECIA_CORS_ORIGINS` | (aucune) | Origines autorisées, séparées par des virgules |

La constante `VAT_RATE = 0.20` y est aussi définie.

### 3.3 Accès aux données (`db.py`, `queries.py`)

- `get_db()` est une **dépendance FastAPI** : une connexion `sqlite3` par requête, `row_factory = sqlite3.Row`, `PRAGMA foreign_keys = ON`, `commit` en fin de requête réussie puis fermeture. Une requête HTTP = une transaction.
- `now()` renvoie l'heure de Paris au format texte `AAAA-MM-JJ HH:MM:SS`, format utilisé pour toutes les dates en base.
- `queries.py` centralise le SQL réutilisé :
  - `TICKET_SELECT` : tickets enrichis (client, numéro de commande, nombre de messages, indicateur `answered`) ;
  - `attach_items()` : ajoute les lignes de commande à une liste de commandes en une seule requête ;
  - `ticket_messages()` / `get_ticket()` : fil de discussion d'un ou plusieurs tickets ;
  - `next_order_number()` (`CMD-AAAA-NNNN`) et `next_ticket_number()` (`TCK-NNNN`).

> **Règle métier clé** : un ticket est **répondu** lorsque le dernier message de son fil (tri `created_at`, puis `id`) a `sender_type = 'support'`. Cette valeur est calculée à la volée, elle n'est pas stockée.

### 3.4 Routeurs

| Routeur | Préfixe / tag | Responsabilités |
|---|---|---|
| `shop.py` | `/api` · *Vitrine & Auth* | Catalogue, connexion par e-mail, inscription, commandes d'un client, création de commande (prix relus en base, totaux HT/TTC calculés côté serveur, statut initial « En attente de validation »), création de ticket (compte obligatoire, vérification que la commande appartient au client, premier message `client`) |
| `admin.py` | `/api/admin` · *Back-Office* | Listes paginées et filtrables (commandes, clients, tickets), fiche client complète, détail de ticket, réponse du support (changement de statut facultatif), changements de statut |
| `dashboard.py` | `/api/admin` · *Back-Office* | KPI sur les `months` derniers mois (6 par défaut, 1 à 24) : CA HT/TTC hors annulations, nombre de commandes, panier moyen, taux d'annulation, ventilations mensuelle, par catégorie et par produit |

La liste exhaustive des routes figure dans le [README](../README.md#api-rest) et sur `/docs`.

### 3.5 Contrats (`schemas.py`)

Modèles Pydantic v2 pour les corps de requête (`CreateOrderRequest`, `CreateTicketRequest`…) et les réponses (`Product`, `Customer`, `Order`, `Ticket`, pages paginées `OrderPage`, `CustomerPage`, `TicketPage`, `CustomerDetail`). Ils alimentent la validation des entrées et la documentation OpenAPI.

---

## 4. Front-end

- **Une seule page** (`index.html`) qui contient à la fois la vitrine (Catalogue, Commande, Mon compte, Service client) et le back-office (Commandes, Clients, Support, Dashboard). Le basculement se fait côté client, sans routeur.
- **Alpine.js** porte l'état (client connecté, panier, onglet actif, filtres) et la réactivité ; **Chart.js** trace les graphiques du tableau de bord.
- `api.js` expose un objet `API` avec une méthode par route ; il construit les query strings, sérialise le JSON et transforme les erreurs FastAPI (`detail`) en messages lisibles.
- `config.js` permet de pointer vers une API hébergée ailleurs (`apiBaseUrl`), auquel cas il faut renseigner `LUTECIA_CORS_ORIGINS` côté serveur.
- Toutes les ressources (polices, bibliothèques) sont locales : l'application fonctionne sans connexion internet.

---

## 5. Flux principaux

### Passage d'une commande

```mermaid
sequenceDiagram
    actor C as Client (navigateur)
    participant F as Front (app.js / api.js)
    participant A as API shop.py
    participant D as SQLite

    C->>F: Valide le panier
    F->>A: POST /api/orders {customer_id, items[]}
    A->>D: Vérifie le client, lit les prix produits
    A->>A: Fusionne les lignes, calcule total HT et TTC
    A->>D: INSERT orders (CMD-AAAA-NNNN, « En attente de validation »)
    A->>D: INSERT order_items (prix unitaire figé)
    A-->>F: 201 Order + items
    F-->>C: Confirmation
```

### Cycle de vie d'un ticket (usage habituel)

```mermaid
stateDiagram-v2
    state "Nouveau" as N
    state "En cours" as EC
    state "En attente" as EA
    state "Terminé" as T
    [*] --> N: POST /api/tickets (message client)
    N --> EC: prise en charge / réponse support
    EC --> EA: attente d'un retour client
    EA --> EC: reprise
    EC --> T
    EA --> T
    N --> T
    T --> [*]
```

Le cycle habituel d'une commande est `En attente de validation` → `Validée` → `En cours de livraison` → `Terminée`, avec `Annulée` possible depuis le back-office.

> L'API **n'impose aucune transition** : `PATCH .../status` (et le statut facultatif de `POST .../reply`) accepte n'importe quelle valeur autorisée par la contrainte `CHECK`. Les diagrammes ci-dessus décrivent l'usage attendu, pas une règle appliquée par le code. Une réponse du support ne change pas le statut si aucun n'est fourni ; elle met seulement à jour `updated_at`.

---

## 6. Production des données (`tools/`)

La base est construite en deux temps : des **textes rédigés par un LLM léger**, puis un **chargement déterministe**.

```mermaid
flowchart TB
    subgraph Generation["1. Rédaction du corpus (facultatif, clé API requise)"]
        GC["generation_config.py<br/>lots : secteurs, régions"] --> GEN
        P["prompts/customers.md<br/>prompts/tickets.md"] --> GEN
        GEN["generate_data.py<br/>Claude Haiku, par lots"] --> VAL["validate_batch.py<br/>doublons, formules creuses, séquences"]
        VAL --> MC["merge_customers.py"] --> CJ[("corpus/customers.json")]
        EXP["export_ticket_batches.py<br/>fiches de tickets"] --> GEN
        VAL --> MT["merge_tickets.py"] --> TJ[("corpus/tickets_corpus.json")]
    end

    subgraph Chargement["2. Construction de la base (déterministe)"]
        CAT["catalog.py<br/>9 offres, prix"] --> PLAN
        ANX["annex.py<br/>20 comptes de démonstration"] --> PLAN
        CJ --> PLAN["plan.py<br/>graine fixe : commandes, statuts, tickets, scénarios"]
        PLAN --> SEED["seed.py<br/>dates relatives au jour d'exécution"]
        TJ --> SEED
        SCH["backend/schema.sql"] --> SEED
        SEED --> DB[("data/lutecia.db")]
    end

    PLAN -. fiches .-> EXP
```

| Script | Rôle |
|---|---|
| `catalog.py` | Catalogue et règles tarifaires (800 €/jour, 45 semaines, +18 % formation, remise Platinium) |
| `annex.py` | 20 comptes de démonstration (identifiants 1 à 20) et leurs scénarios forcés |
| `generation_config.py` | Découpage des lots de génération (secteurs, régions) |
| `generate_data.py` | Appels au modèle par lots, reprise sur les lots déjà valides |
| `validate_batch.py` | Contrôles qualité d'un lot |
| `merge_customers.py`, `merge_tickets.py` | Fusion et dédoublonnage vers `data/corpus/` |
| `export_ticket_batches.py` | Produit les fiches de tickets à rédiger à partir du plan |
| `plan.py` | Applique les contraintes chiffrées avec une graine fixe (`make check` le vérifie) |
| `seed.py` | Recrée la base depuis `schema.sql`, le plan et le corpus ; option `--date` pour fixer la date de référence |

**Propriété importante** : `seed.py` exprime toutes les dates relativement au jour d'exécution. Le contenu est identique d'une exécution à l'autre, seules les dates glissent, ce qui garde le tableau de bord (6 derniers mois) toujours alimenté.

---

## 7. Choix techniques et limites

| Choix | Raison |
|---|---|
| SQLite fichier, livré dans le dépôt | Zéro installation, exploration directe en SQL |
| `sqlite3` + SQL explicite, sans ORM | Requêtes lisibles et réutilisables par les stagiaires |
| Front sans build (Alpine.js, Chart.js vendorisés) | Fonctionne hors ligne, code lisible tel quel |
| Un seul processus sert API et front | Une commande pour tout lancer, pas de CORS par défaut |
| Dates en texte ISO, heure de Paris | Simplicité des comparaisons et des agrégats SQL |
| Pas de Docker ni de serveur MCP fourni | Les serveurs MCP et agents sont l'objet des exercices |

**Limites assumées** : aucune authentification ni autorisation (connexion par e-mail seul, back-office ouvert), pas de paiement, pas de concurrence d'écriture sérieuse (SQLite, numérotation par `MAX + 1`). **Ne jamais exposer l'application sur internet.**
