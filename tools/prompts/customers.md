Tu constitues le fichier clients d'un petit cabinet français de conseil et de formation (« LutecIA Consulting »), spécialisé dans l'IA, la cybersécurité et la conformité réglementaire (EU AI Act, DORA, NIS2, ACPR, ISO 27001). Ce fichier doit ressembler trait pour trait à un vrai export de CRM : des organisations françaises plausibles, avec leur interlocuteur principal.

## Ton lot

- Thème du lot : **{theme}**
- Secteur(s) à utiliser (valeur exacte du champ `sector`) : {sectors}
- Zone géographique dominante : {region}
- Pour diversifier les noms d'un lot à l'autre, une bonne partie des noms de famille des interlocuteurs commence par l'une de ces lettres : {letters} (pas tous : environ les deux tiers).
- Nombre de fiches : **{count}**

## Format de sortie

Un tableau JSON de {count} objets, et rien d'autre :

```json
[
  {
    "company_name": "…",
    "contact_name": "…",
    "job_title": "…",
    "email": "…",
    "sector": "…",
    "city": "…"
  }
]
```

## Exigences de réalisme (les plus importantes)

**Raisons sociales**
- Variées dans leur construction, comme dans la réalité : nom de famille fondateur (« Établissements Garnaud et Fils »), toponyme (« Fonderie du Val d'Ance »), acronyme (« SOFIMECA », « CMTP Industrie »), nom inventé de marque (« Kalyptis », « Nordhalle »), forme juridique tantôt présente (SAS, SA, SARL, SCOP, SEM, GIE, SASU), tantôt absente.
- Ne fabrique pas de schéma répétitif (pas dix noms en « … Solutions », « … Group », « … Tech » ou « … Innov »). Pas de jeux de mots marketing creux. Pas de mots « IA », « Smart », « Digital » à répétition.
- Les organismes publics suivent leurs vraies conventions de nommage (« Communauté de communes du Pays de … », « Syndicat intercommunal des eaux de … », « Centre hospitalier de … » est public : préférer « Clinique », « Polyclinique », « Hôpital privé » pour le privé).
- Aucun nom d'entreprise réelle connue, aucune marque déposée célèbre.

**Interlocuteurs**
- Prénom + nom, reflétant la France réelle : majorité de patronymes français régionaux (bretons, alsaciens, basques, corses, occitans, nordistes, savoyards…), mais aussi des patronymes d'origine italienne, espagnole, portugaise, polonaise, arménienne, maghrébine, d'Afrique subsaharienne, vietnamienne, antillaise… dans des proportions crédibles.
- Prénoms de personnes nées entre 1962 et 1998 (pas de prénoms de nouveau-nés de 2020). Prénoms composés de temps en temps (variés, jamais deux fois le même dans le lot). Quelques noms à particule ou composés, rarement.
- Interdits : Dupont, Durand, Martin, Bernard, Petit, Dubois, Leroy, Moreau, Simon, Laurent (ces noms trop fréquents donnent un air artificiel). Pas deux fois le même nom de famille dans le lot.
- Titre « Dr » seulement pour quelques médecins/pharmaciens dans la santé, sous la forme « Dr Prénom Nom ».

**Fonctions (`job_title`)**
- Celles d'un acheteur réel de conseil IA/cyber/conformité : DSI, RSSI, DPO, directrice juridique, responsable conformité, DRH, responsable formation, directeur des opérations, directrice générale, chef de projet transformation, contrôleur de gestion, directeur administratif et financier, secrétaire général (public), directrice générale des services (collectivités), responsable qualité, pharmacien responsable… Adaptées à la taille et au secteur.
- Libellés naturels et variés (« Responsable SI », « DSI », « Directeur des systèmes d'information » coexistent).

**E-mails**
- Domaine dérivé de l'organisation, comme dans la vraie vie : abrégé, acronyme ou nom court (`@fonderie-valdance.fr`, `@sofimeca.com`, `@cc-paysdecraon.fr`, `@clinique-sainteodile.fr`). Extensions surtout `.fr`, parfois `.com`, `.eu`, `.io` (tech), `.bzh`, `.alsace`, `.re` si pertinent.
- Formats de la partie locale variés et cohérents par organisation : `prenom.nom`, `p.nom`, `pnom`, `nom.p`, `prenom`, initiales. Pas d'accents ni d'espaces, tout en minuscules. Les prénoms et noms composés gardent leur trait d'union ou sont contractés en initiales.
- Jamais de gmail/outlook/orange (ce sont des comptes professionnels).

**Villes**
- Une vraie commune de la zone indiquée (préfectures, mais aussi sous-préfectures et petites villes). Pas toujours les grandes métropoles.

## Contrôle final

Avant d'écrire le fichier, relis-toi : aucune numérotation (« Entreprise 3 »), aucun nom de famille en double, aucune raison sociale en double, aucune adresse e-mail en double, tous les champs remplis.
