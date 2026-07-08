"""
Script principal de démonstration du projet "Gestion de parc informatique réseau".

Ce script illustre l'ensemble des fonctionnalités attendues par le cahier des
charges (§5.4) :
1. Création de plusieurs sites avec équipements mixtes.
2. Enregistrement d'incidents sur des équipements.
3. Génération d'un rapport d'état du parc par site.
4. Export et rechargement de l'état du parc depuis JSON.
5. Export CSV des incidents et persistance SQLite avec requêtes métier.
"""

from __future__ import annotations
import logging
from datetime import datetime, timedelta

from logging_config import configurer_logging
from models.parc import Parc
from models.site import Site
from models.routeur import Routeur
from models.switch import Switch
from models.firewall import Firewall
from models.point_acces import PointAcces
from models.enums import SeveriteIncident
from persistence.json_store import exporter_parc_json, importer_parc_json
from persistence.csv_export import exporter_incidents_csv
from database.db_manager import GestionnaireBaseDeDonnees
from exceptions import ParcInformatiqueError

logger = logging.getLogger(__name__)


def construire_parc_demo() -> Parc:
    """Construit un parc de démonstration avec 2 sites et des équipements mixtes."""
    parc = Parc("ISI Dakar")

    # --- Site 1 : Siège ---
    siege = Site("Siege", "Dakar")
    siege.ajouter_equipement(Routeur("routeur-siege-01", "10.0.0.1", debit_wan_mbps=200))
    siege.ajouter_equipement(Switch("switch-siege-01", "10.0.0.2", nb_ports=48))
    siege.ajouter_equipement(Firewall("firewall-siege-01", "10.0.0.3", niveau_securite="ELEVE"))
    siege.ajouter_equipement(PointAcces("ap-siege-01", "10.0.0.4", ssid="ISI-STAFF", max_clients=50))
    parc.ajouter_site(siege)

    # --- Site 2 : Annexe ---
    annexe = Site("Annexe", "Thies")
    annexe.ajouter_equipement(Routeur("routeur-annexe-01", "10.0.1.1", debit_wan_mbps=100))
    annexe.ajouter_equipement(Switch("switch-annexe-01", "10.0.1.2", nb_ports=24))
    annexe.ajouter_equipement(Firewall("firewall-annexe-01", "10.0.1.3", niveau_securite="MOYEN"))
    parc.ajouter_site(annexe)

    return parc


def demo_incidents(parc: Parc) -> None:
    """Déclare quelques incidents et illustre le cycle complet : création, prise en charge, résolution."""
    routeur_siege = parc.get_site("Siege").get_equipement("10.0.0.1")
    incident_1 = routeur_siege.declarer_incident("Perte de connectivité WAN intermittente", SeveriteIncident.MAJEURE)
    routeur_siege.prendre_en_charge_incident(incident_1.identifiant)
    routeur_siege.resoudre_incident(incident_1.identifiant)

    switch_annexe = parc.get_site("Annexe").get_equipement("10.0.1.2")
    incident_2 = switch_annexe.declarer_incident("Port 12 en erreur (CRC)", SeveriteIncident.MINEURE)
    switch_annexe.prendre_en_charge_incident(incident_2.identifiant)
    # Incident volontairement laissé EN_COURS (non résolu) pour illustrer un cas réel.

    firewall_siege = parc.get_site("Siege").get_equipement("10.0.0.3")
    firewall_siege.declarer_incident("Tentative d'intrusion détectée", SeveriteIncident.CRITIQUE)
    # Incident volontairement laissé OUVERT (non pris en charge).


def afficher_rapport(parc: Parc) -> None:
    print("\n=== Rapport d'état du parc par site ===")
    for rapport in parc.rapport_global():
        print(f"  - {rapport['site']} ({rapport['ville']}) : "
              f"{rapport['total_equipements']} équipement(s), "
              f"{rapport['actifs']} actif(s), {rapport['en_panne']} en panne")


def main() -> None:
    configurer_logging()
    logger.info("Démarrage de la démonstration du parc informatique.")

    try:
        parc = construire_parc_demo()
        demo_incidents(parc)
        afficher_rapport(parc)

        # 4. Export / rechargement JSON
        exporter_parc_json(parc, "data/parc.json")
        parc_recharge = importer_parc_json("data/parc.json")
        print(f"\nParc rechargé depuis JSON : {parc_recharge}")

        # Export CSV des incidents des 7 derniers jours
        nb_lignes = exporter_incidents_csv(
            parc, "exports/incidents.csv",
            depuis=datetime.now() - timedelta(days=7),
            jusqua=datetime.now(),
        )
        print(f"Export CSV : {nb_lignes} incident(s) exporté(s) vers exports/incidents.csv")

        # Persistance SQLite + requêtes métier
        bdd = GestionnaireBaseDeDonnees("data/parc.db")
        bdd.synchroniser_depuis_parc(parc)

        print("\n=== Requêtes métier SQLite ===")
        print("1. Historique incidents routeur-siege-01 :")
        for ligne in bdd.historique_incidents_par_equipement("10.0.0.1"):
            print(f"   - {dict(ligne)}")

        print("2. Équipements en panne par site :")
        for ligne in bdd.equipements_en_panne_par_site():
            print(f"   - {dict(ligne)}")

        print(f"3. Durée moyenne de résolution (h) : {bdd.duree_moyenne_resolution()}")

        print("4. Top équipements par nombre d'incidents :")
        for ligne in bdd.equipements_avec_plus_incidents():
            print(f"   - {dict(ligne)}")

        # 5. BONUS : alerte automatique si un équipement dépasse un seuil d'incidents
        print("\n=== BONUS : alertes de seuil d'incidents (seuil=0 incident sur 30 jours) ===")
        # Seuil volontairement bas pour la démo, afin de voir apparaître des alertes.
        alertes = parc.alertes_seuil_incidents(seuil=0, periode_jours=30)
        if alertes:
            for alerte in alertes:
                print(f"   ⚠️  {alerte['equipement']} ({alerte['ip']}, site {alerte['site']}) : "
                      f"{alerte['nb_incidents']} incident(s) sur 30 jours")
        else:
            print("   Aucun équipement ne dépasse le seuil.")

    except ParcInformatiqueError as erreur_metier:
        logger.error("Erreur métier : %s", erreur_metier)
        print(f"Erreur : {erreur_metier}")


if __name__ == "__main__":
    main()
