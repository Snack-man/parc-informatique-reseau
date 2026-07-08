"""
Persistance SQLite : tables `equipements` et `interventions` (liées par clé
étrangère), et requêtes métier (pas de simple SELECT *).
"""

from __future__ import annotations
import sqlite3
import logging
from pathlib import Path
from contextlib import contextmanager

from models.parc import Parc

logger = logging.getLogger(__name__)


class GestionnaireBaseDeDonnees:
    """Encapsule toutes les opérations SQLite du parc informatique."""

    def __init__(self, chemin_db: str) -> None:
        self.chemin_db = chemin_db
        Path(chemin_db).parent.mkdir(parents=True, exist_ok=True)
        self._creer_tables()

    @contextmanager
    def _connexion(self):
        """Fournit une connexion SQLite dans un contexte `with`, avec clés étrangères activées."""
        connexion = sqlite3.connect(self.chemin_db)
        connexion.execute("PRAGMA foreign_keys = ON;")
        connexion.row_factory = sqlite3.Row
        try:
            yield connexion
            connexion.commit()
        except sqlite3.Error as erreur:
            connexion.rollback()
            logger.error("Erreur SQLite, rollback effectué : %s", erreur)
            raise
        finally:
            connexion.close()

    def _creer_tables(self) -> None:
        with self._connexion() as connexion:
            connexion.execute("""
                CREATE TABLE IF NOT EXISTS equipements (
                    ip TEXT PRIMARY KEY,
                    nom TEXT NOT NULL,
                    type_equipement TEXT NOT NULL,
                    site TEXT NOT NULL,
                    etat TEXT NOT NULL
                );
            """)
            connexion.execute("""
                CREATE TABLE IF NOT EXISTS interventions (
                    id TEXT PRIMARY KEY,
                    equipement_ip TEXT NOT NULL,
                    description TEXT NOT NULL,
                    severite TEXT NOT NULL,
                    statut TEXT NOT NULL,
                    date_creation TEXT NOT NULL,
                    date_resolution TEXT,
                    FOREIGN KEY (equipement_ip) REFERENCES equipements (ip)
                        ON DELETE CASCADE
                );
            """)
        logger.info("Tables SQLite vérifiées/créées dans %s", self.chemin_db)

    def synchroniser_depuis_parc(self, parc: Parc) -> None:
        """Vide et repeuple les tables à partir de l'état courant du parc en mémoire."""
        with self._connexion() as connexion:
            connexion.execute("DELETE FROM interventions;")
            connexion.execute("DELETE FROM equipements;")
            for site in parc.sites:
                for equipement in site.equipements:
                    connexion.execute(
                        "INSERT INTO equipements (ip, nom, type_equipement, site, etat) VALUES (?, ?, ?, ?, ?);",
                        (equipement.ip, equipement.nom, equipement.type_equipement.value,
                         site.nom, equipement.etat.value),
                    )
                    for incident in equipement.incidents:
                        connexion.execute(
                            """INSERT INTO interventions
                               (id, equipement_ip, description, severite, statut, date_creation, date_resolution)
                               VALUES (?, ?, ?, ?, ?, ?, ?);""",
                            (incident.identifiant, equipement.ip, incident.description,
                             incident.severite.value, incident.statut.value,
                             incident.date_creation.isoformat(),
                             incident.date_resolution.isoformat() if incident.date_resolution else None),
                        )
        logger.info("Base SQLite synchronisée avec l'état du parc.")

    # ---- Requêtes métier (4 requêtes différentes, pas de SELECT *) ----

    def historique_incidents_par_equipement(self, ip: str) -> list[sqlite3.Row]:
        """Requête 1 : historique complet des incidents d'un équipement donné."""
        with self._connexion() as connexion:
            curseur = connexion.execute(
                """SELECT description, severite, statut, date_creation, date_resolution
                   FROM interventions WHERE equipement_ip = ? ORDER BY date_creation;""",
                (ip,),
            )
            return curseur.fetchall()

    def equipements_en_panne_par_site(self) -> list[sqlite3.Row]:
        """Requête 2 : nombre d'équipements en panne, regroupés par site."""
        with self._connexion() as connexion:
            curseur = connexion.execute(
                """SELECT site, COUNT(*) AS nb_en_panne
                   FROM equipements WHERE etat = 'EN_PANNE'
                   GROUP BY site ORDER BY nb_en_panne DESC;"""
            )
            return curseur.fetchall()

    def duree_moyenne_resolution(self) -> float | None:
        """Requête 3 : durée moyenne de résolution (en heures) de tous les incidents résolus."""
        with self._connexion() as connexion:
            curseur = connexion.execute(
                """SELECT AVG(
                        (julianday(date_resolution) - julianday(date_creation)) * 24.0
                   ) AS duree_moyenne
                   FROM interventions WHERE date_resolution IS NOT NULL;"""
            )
            resultat = curseur.fetchone()
            return round(resultat["duree_moyenne"], 2) if resultat and resultat["duree_moyenne"] is not None else None

    def equipements_avec_plus_incidents(self, limite: int = 5) -> list[sqlite3.Row]:
        """Requête 4 : classement des équipements par nombre total d'incidents déclarés."""
        with self._connexion() as connexion:
            curseur = connexion.execute(
                """SELECT e.nom, e.ip, e.site, COUNT(i.id) AS nb_incidents
                   FROM equipements e
                   LEFT JOIN interventions i ON i.equipement_ip = e.ip
                   GROUP BY e.ip
                   ORDER BY nb_incidents DESC
                   LIMIT ?;""",
                (limite,),
            )
            return curseur.fetchall()
