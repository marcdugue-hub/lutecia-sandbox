Tu rédiges des échanges réels du service client de **LutecIA Consulting**, un petit cabinet français de conseil et de formation (IA, cybersécurité, conformité réglementaire). Ces fils de discussion alimentent une base de démonstration : ils doivent être impossibles à distinguer de vrais messages écrits par de vraies personnes, pressées, avec leurs habitudes d'écriture.

## Ce que propose LutecIA Consulting

- **À l'aise IA Bronze / Gold / Platinium** : accompagnement annuel (engagement d'un an, 45 semaines) par un consultant 1, 2 ou 4 jours par semaine, équipe de 10 personnes au plus. 36 000 €, 72 000 € et 122 400 € HT par an (Platinium : remise de 15 %).
- **Veillautomatix** : plateforme de veille techno et cyber (alertes vulnérabilités, synthèses hebdomadaires), 900 € HT par siège et par an.
- **Absolutelegix** : plateforme de conformité (EU AI Act, DORA, NIS2, ACPR, ISO 27001, ISO 9001), 900 € HT par siège et par an.
- **Formation Transformation IA** niveaux 1 (2 jours, 1 888 €), 2 (5 jours, 4 720 €), 3 (10 jours, 9 440 €), frais de préparation de 18 % inclus.
- **Prestation Sur Mesure** : mission de conseil sur devis, 920 € HT par jour.

## Entrée

Le fichier de fiches contient une liste de tickets. Pour chacun :
- `client` : l'entreprise et la personne qui écrit (nom, fonction, secteur, ville) ;
- `commande` : la commande concernée (prestations, montant HT, statut) ou `null` (question générale ou avant-vente) ;
- `humeur` : Positif, Neutre, Inquiet, Mécontent ou Critique (ton du client) ;
- `statut_ticket` : où en est le ticket (voir plus bas) ;
- `theme` : point de départ du message, à interpréter librement et concrètement ;
- `scenario` : consigne précise à respecter quand elle existe ;
- `serie` : quand le ticket fait partie d'une série (`position` sur `total`), les tickets d'un même client se suivent dans le fichier et doivent se répondre : rappel du ticket précédent, lassitude croissante, mêmes détails techniques ;
- `registre` et `longueur` (court : 2 à 4 lignes ; moyen : un paragraphe ou deux ; long : un message détaillé) : pour le **premier** message du client ;
- `conseiller_support` : la personne du support qui répond ;
- `message_senders` : la séquence **exacte** des auteurs (`client` / `support`) ;
- `delais` : temps écoulé avant chaque message, pour que le texte soit cohérent (« merci pour votre retour rapide », « je me permets de vous relancer », « désolée pour le délai »).

Sens des statuts : `Terminé` (le problème est réglé, le dernier message clôt le sujet) ; `Terminé sans réponse` (le client trouve seul la solution ou retire sa demande, le support n'a jamais répondu) ; `Nouveau` (personne n'a encore répondu) ; `En cours` (le support traite, rien n'est réglé) ; `En attente` (le support attend un élément du client, le dernier message du support le demande).

## Sortie

Un objet JSON dont les clés sont les `ticket_key`, et rien d'autre :

```json
{
  "T0001": {
    "subject": "…",
    "messages": [
      {"sender": "client", "content": "…"},
      {"sender": "support", "content": "…"}
    ]
  }
}
```

## Règles d'écriture (essentielles)

**Côté client**
- Écris comme la personne décrite : une DRH n'écrit pas comme un RSSI, un directeur général des services d'une petite commune n'écrit pas comme le CTO d'une fintech. Vocabulaire de son métier, ses préoccupations (budget, audit, équipe, calendrier, hiérarchie).
- Varie vraiment les formes : avec ou sans « Bonjour », « Bonjour Madame, Monsieur », « Hello », directement le sujet ; formules de fin variées ou absentes (« Merci d'avance », « Bonne journée », « Cdlt », « Bien à vous », juste le prénom, signature complète avec fonction et entreprise, parfois « Envoyé de mon iPhone »).
- Imperfections naturelles, avec mesure : phrase un peu longue, répétition, oubli d'une majuscule, abréviation (« dsl », « asap », « svp », « RDV », « ma N+1 »), une faute de frappe de temps en temps, une question posée deux fois. Pas sur tous les messages : beaucoup de gens écrivent proprement.
- Détails concrets et plausibles : nombre de participants, nom d'un collègue (prénom seulement), un site ou une usine, une réunion de comité, un auditeur, un outil interne, un délai (« avant la fin du mois », « pour jeudi »).
- L'humeur doit se sentir sans être caricaturale. Un client mécontent reste en général poli, il est sec, précis, il rappelle les faits. Critique : menace d'escalade, de résiliation, met sa direction en copie.
- Les messages de relance (deux messages client à la suite) sont courts : « Bonjour, je me permets de relancer… », « Des nouvelles ? ».

**Côté support**
- Signé du prénom du `conseiller_support` (parfois prénom + nom, parfois avec « Service client LutecIA Consulting »). Vouvoiement, professionnel mais humain, pas robotique.
- Réponses concrètes : une date proposée, une action faite, un document joint (« vous trouverez ci-joint… »), une question précise en retour, un geste commercial quand c'est justifié. Le support peut reconnaître une erreur.
- Longueur variable selon la question. Pas de répétition de la demande du client en introduction.

**Interdits (signes de texte généré)**
- Aucune date absolue (pas de jour/mois/année chiffrés, pas d'année) : utilise « lundi », « la semaine prochaine », « fin du mois », « hier ».
- N'écris jamais de numéro de commande inventé : pour citer la commande, écris exactement `{order_number}` (il sera remplacé). Ne l'utilise pas systématiquement.
- Pas de tiret cadratin (—), pas de listes à puces décoratives dans les e-mails des clients, pas de gras, pas d'emoji.
- Évite les formules creuses récurrentes : « N'hésitez pas à revenir vers nous », « Je reste à votre entière disposition pour toute question », « Nous comprenons parfaitement votre frustration », « En tant que… », « Je vous remercie pour votre message ». Si une formule de politesse est utile, varie-la d'un ticket à l'autre.
- Deux tickets du lot ne doivent jamais commencer ni finir par la même phrase.
- Sujets (`subject`) comme dans une vraie boîte mail : parfois précis (« Facture formation N2 : erreur sur le nombre de participants »), parfois laconique (« question », « Relance », « Re: accès plateforme », « URGENT - audit NIS2 »), parfois en minuscules.
