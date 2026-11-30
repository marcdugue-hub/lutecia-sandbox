# Schéma de la base de données

Base SQLite 3 : `data/lutecia.db`. Source de vérité du schéma : [`backend/schema.sql`](../backend/schema.sql).

Toutes les dates sont stockées en texte ISO `AAAA-MM-JJ HH:MM:SS` (heure de Paris). Les clés étrangères sont activées à chaque connexion (`PRAGMA foreign_keys = ON`).

## Diagramme entité-relation

```mermaid
erDiagram
    customers ||--o{ orders : "passe"
    customers ||--o{ support_tickets : "ouvre"
    orders ||--|{ order_items : "contient"
    products ||--o{ order_items : "est commandé dans"
    orders |o--o{ support_tickets : "concerne (facultatif)"
    support_tickets ||--|{ ticket_messages : "fil de discussion"

    customers {
        INTEGER id PK
        TEXT company_name "NOT NULL"
        TEXT contact_name "NOT NULL"
        TEXT job_title
        TEXT email UK "NOT NULL"
        TEXT sector
        TEXT city
        DATETIME created_at "NOT NULL"
    }

    products {
        INTEGER id PK
        TEXT category "Accompagnement | Plateforme IA | Formation | Conseil"
        TEXT name "NOT NULL"
        TEXT description "NOT NULL"
        REAL unit_price_ht "prix facturé, remise incluse"
        TEXT unit_label "an | siège / an | session | jour"
        REAL undiscounted_price_ht "prix avant remise"
        TEXT pricing_note "détail du calcul"
    }

    orders {
        INTEGER id PK
        TEXT order_number UK "CMD-AAAA-NNNN"
        INTEGER customer_id FK "customers.id"
        TEXT status "voir statuts"
        REAL total_ht "NOT NULL"
        REAL total_ttc "NOT NULL"
        DATETIME created_at "NOT NULL"
    }

    order_items {
        INTEGER id PK
        INTEGER order_id FK "orders.id, ON DELETE CASCADE"
        INTEGER product_id FK "products.id"
        INTEGER quantity "CHECK > 0"
        REAL unit_price_ht "prix figé à la commande"
        REAL subtotal_ht "NOT NULL"
    }

    support_tickets {
        INTEGER id PK
        TEXT ticket_number UK "TCK-NNNN"
        INTEGER customer_id FK "customers.id"
        INTEGER order_id FK "orders.id, NULL possible"
        TEXT subject "NOT NULL"
        TEXT status "Nouveau | En cours | En attente | Terminé"
        TEXT sentiment "Positif | Neutre | Inquiet | Mécontent | Critique"
        DATETIME created_at "NOT NULL"
        DATETIME updated_at "NOT NULL"
    }

    ticket_messages {
        INTEGER id PK
        INTEGER ticket_id FK "support_tickets.id, ON DELETE CASCADE"
        TEXT sender_type "client | support"
        TEXT content "NOT NULL"
        DATETIME created_at "NOT NULL"
    }
```

## Tables

| Table | Volume | Rôle |
|---|---|---|
| `customers` | 1 364 | Comptes clients (entreprises et organisations) ; 150 n'ont jamais commandé |
| `products` | 9 | Catalogue des offres |
| `orders` | 2 233 | En-têtes de commande, totaux HT/TTC |
| `order_items` | ~2 900 | Lignes de commande (1 à 3 par commande) |
| `support_tickets` | 2 000 | Demandes au service client, liées ou non à une commande |
| `ticket_messages` | ~4 300 | Messages successifs d'un ticket, côté client ou support |

## Relations

| Relation | Cardinalité | Clé étrangère | Suppression |
|---|---|---|---|
| Client → commandes | 1 à 0..n | `orders.customer_id` | restreinte |
| Commande → lignes | 1 à 1..n | `order_items.order_id` | **cascade** |
| Produit → lignes | 1 à 0..n | `order_items.product_id` | restreinte |
| Client → tickets | 1 à 0..n | `support_tickets.customer_id` | restreinte |
| Commande → tickets | 0..1 à 0..n | `support_tickets.order_id` (NULL autorisé) | restreinte |
| Ticket → messages | 1 à 1..n | `ticket_messages.ticket_id` | **cascade** |

## Valeurs contrôlées (`CHECK`)

| Colonne | Valeurs |
|---|---|
| `products.category` | `Accompagnement`, `Plateforme IA`, `Formation`, `Conseil` |
| `products.unit_label` | `an`, `siège / an`, `session`, `jour` |
| `orders.status` | `En attente de validation`, `Validée`, `En cours de livraison`, `Terminée`, `Annulée` |
| `support_tickets.status` | `Nouveau`, `En cours`, `En attente`, `Terminé` |
| `support_tickets.sentiment` | `Positif`, `Neutre`, `Inquiet`, `Mécontent`, `Critique` (NULL pour un ticket créé depuis le site) |
| `ticket_messages.sender_type` | `client`, `support` |
| `order_items.quantity` | strictement positive |

## Index

| Index | Colonnes | Usage |
|---|---|---|
| `idx_orders_customer` | `orders(customer_id)` | Commandes d'un client |
| `idx_orders_created` | `orders(created_at)` | Tableau de bord par période |
| `idx_items_order` | `order_items(order_id)` | Lignes d'une commande |
| `idx_tickets_customer` | `support_tickets(customer_id)` | Tickets d'un client |
| `idx_tickets_status` | `support_tickets(status)` | Filtre du back-office |
| `idx_messages_ticket` | `ticket_messages(ticket_id)` | Fil d'un ticket |

Les colonnes `UNIQUE` (`customers.email`, `orders.order_number`, `support_tickets.ticket_number`) disposent en plus de leur index implicite.

## Règles de gestion non portées par le schéma

- **Ticket répondu** : le dernier message du fil (tri `created_at`, puis `id`) vient du support. Calculé à la lecture, non stocké.
- **Totaux** : `orders.total_ttc = total_ht × 1,20` ; `total_ht` est la somme des `subtotal_ht`, eux-mêmes `quantity × unit_price_ht`. Calculés par l'API à la création.
- **Prix figé** : `order_items.unit_price_ht` copie le prix du produit au moment de la commande ; une évolution du catalogue ne modifie pas l'historique.
- **Chiffre d'affaires** : les agrégats du tableau de bord excluent les commandes `Annulée`.
- **Cohérence ticket / commande** : lorsqu'un ticket référence une commande, celle-ci appartient au même client (vérifié par l'API, pas par une contrainte SQL).
- **Annulations** : dans les données fournies, toute commande annulée est accompagnée d'un ticket qui l'explique.
