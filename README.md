# Gestion de parc informatique réseau

Projet de fin de semestre — L2 Réseaux Informatiques, ISI Dakar
Module : Programmation Orientée Objet & Persistance des données
Formateur : M. HAMANE — Année 2025-2026

## Description

Ce projet permet de gérer le parc d'équipements réseau (routeurs, switchs,
firewalls, points d'accès) répartis sur plusieurs sites d'une entreprise,
ainsi que l'historique des incidents techniques rencontrés sur chaque
équipement.

Fonctionnalités principales :
- Gestion de sites et d'équipements réseau hétérogènes (héritage + polymorphisme).
- Déclaration, **prise en charge** et résolution d'incidents techniques par
  équipement (cycle complet OUVERT → EN_COURS → RESOLU).
- Génération de rapports d'état du parc (par site, équipements en panne/actifs).
- Export/import complet de l'état du parc au format JSON.
- Export des incidents au format CSV (avec filtrage par période).
- Persistance en base SQLite avec requêtes métier (historique, pannes, durée
  moyenne de résolution, classement des équipements les plus impactés).
- **Bonus** : alerte automatique si un équipement dépasse un seuil
  d'incidents sur une période glissante donnée.

## Structure du projet

```
parc_informatique/
├── main.py                     # Script de démonstration (point d'entrée)
├── logging_config.py           # Configuration centralisée du logging
├── exceptions.py                # Exceptions métier personnalisées
├── requirements.txt
├── CONTRIBUTIONS.md
├── README.md
├── models/
│   ├── enums.py                 # TypeEquipement, EtatEquipement, SeveriteIncident, StatutIncident
│   ├── equipement_base.py       # Classe abstraite EquipementBase
│   ├── routeur.py               # Classe Routeur
│   ├── switch.py                # Classe Switch
│   ├── firewall.py              # Classe Firewall
│   ├── point_acces.py           # Classe PointAcces
│   ├── incident.py              # Classe Incident (composition)
│   ├── site.py                  # Classe Site (agrégation)
│   └── parc.py                  # Classe Parc (conteneur global)
├── persistence/
│   ├── json_store.py            # Export/import JSON
│   └── csv_export.py            # Export CSV des incidents
├── database/
│   └── db_manager.py            # Gestionnaire SQLite (tables + requêtes métier)
├── data/                        # Fichiers générés : parc.json, parc.db
├── exports/                     # Fichiers générés : incidents.csv
├── logs/                        # Fichiers générés : parc.log
└── tests/                       # Tests unitaires
```

## Architecture orientée objet

- **Classe abstraite** : `EquipementBase` impose les méthodes abstraites
  `ping()` et `configurer()`.
- **Classes filles concrètes** : `Routeur`, `Switch`, `Firewall`, `PointAcces`,
  chacune avec ses attributs et sa logique de configuration propres.
- **Enum** : `TypeEquipement`, `EtatEquipement`, `SeveriteIncident`, `StatutIncident`.
- **Agrégation** : `Site` reçoit des objets `Equipement` créés en dehors de
  lui via `ajouter_equipement()` — un équipement peut exister indépendamment
  d'un site.
- **Composition** : chaque `Equipement` crée et possède ses propres objets
  `Incident` — un incident n'a pas de sens hors du contexte de l'équipement
  qui l'a généré.

## Installation

1. Cloner le dépôt :
   ```bash
   git clone <url-du-depot>
   cd parc_informatique
   ```

2. Créer un environnement virtuel (recommandé) :
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/Mac
   ```

3. Installer les dépendances :
   ```bash
   pip install -r requirements.txt
   ```

   > Le projet n'utilise que la bibliothèque standard de Python (aucune
   > dépendance externe obligatoire). `requirements.txt` est fourni pour
   > respecter le cahier des charges et pour d'éventuelles dépendances de
   > développement (tests, linting).

## Utilisation

Lancer la démonstration complète :

```bash
python3 main.py
```

Ce script va :
1. Créer un parc avec 2 sites et 7 équipements.
2. Déclarer et résoudre quelques incidents.
3. Afficher un rapport d'état du parc.
4. Exporter le parc en JSON (`data/parc.json`) puis le recharger.
5. Exporter les incidents en CSV (`exports/incidents.csv`).
6. Synchroniser une base SQLite (`data/parc.db`) et exécuter 4 requêtes métier.

Les logs sont écrits simultanément dans la console et dans `logs/parc.log`.

## Tests

```bash
python3 -m unittest discover tests
```

## Auteurs

Voir [CONTRIBUTIONS.md](./CONTRIBUTIONS.md) pour la répartition détaillée du
travail entre les membres du groupe.
