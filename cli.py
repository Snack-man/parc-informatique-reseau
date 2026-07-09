"""
Interface interactive en ligne de commande (CLI) pour le parc informatique
réseau.

Contrairement à main.py (qui exécute un scénario de démonstration fixe et
automatique), ce script laisse l'utilisateur choisir lui-même ses actions via
un menu, dans un état "exploitable en conditions réelles" (§1 du sujet).
"""

from __future__ import annotations
import logging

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

# État global de la session (un seul parc en mémoire pendant l'exécution).
parc = Parc("ISI Dakar")


# ---------------------------------------------------------------------------
# Utilitaires d'affichage / saisie
# ---------------------------------------------------------------------------

def saisir(message: str) -> str:
    return input(message).strip()


def choisir_site() -> Site | None:
    if not parc.sites:
        print("Aucun site n'existe encore. Créez-en un d'abord (option 1).")
        return None
    print("Sites disponibles :", ", ".join(s.nom for s in parc.sites))
    nom = saisir("Nom du site : ")
    return parc.get_site(nom)


def choisir_equipement(site: Site):
    if not site.equipements:
        print(f"Le site {site.nom} n'a aucun équipement.")
        return None
    for equipement in site.equipements:
        print(f"  - {equipement.ip} : {equipement}")
    ip = saisir("IP de l'équipement : ")
    return site.get_equipement(ip)


# ---------------------------------------------------------------------------
# Actions du menu
# ---------------------------------------------------------------------------

def action_creer_site() -> None:
    nom = saisir("Nom du site : ")
    ville = saisir("Ville : ")
    parc.ajouter_site(Site(nom, ville))
    print(f"Site '{nom}' créé avec succès.")


def action_ajouter_equipement() -> None:
    site = choisir_site()
    if site is None:
        return

    print("Types disponibles : 1) Routeur  2) Switch  3) Firewall  4) PointAcces")
    choix = saisir("Choix (1-4) : ")

    nom = saisir("Nom de l'équipement : ")
    ip = saisir("Adresse IP : ")

    if choix == "1":
        debit = int(saisir("Débit WAN (Mbps) : "))
        equipement = Routeur(nom, ip, debit_wan_mbps=debit)
    elif choix == "2":
        nb_ports = int(saisir("Nombre de ports : "))
        equipement = Switch(nom, ip, nb_ports=nb_ports)
    elif choix == "3":
        niveau = saisir("Niveau de sécurité (BAS/MOYEN/ELEVE) : ")
        equipement = Firewall(nom, ip, niveau_securite=niveau)
    elif choix == "4":
        ssid = saisir("SSID : ")
        max_clients = int(saisir("Nombre max de clients : "))
        equipement = PointAcces(nom, ip, ssid=ssid, max_clients=max_clients)
    else:
        print("Choix invalide.")
        return

    site.ajouter_equipement(equipement)
    print(f"Équipement '{nom}' ajouté au site '{site.nom}'.")


def action_declarer_incident() -> None:
    site = choisir_site()
    if site is None:
        return
    equipement = choisir_equipement(site)
    if equipement is None:
        return

    description = saisir("Description de l'incident : ")
    print("Sévérité : 1) MINEURE  2) MAJEURE  3) CRITIQUE")
    choix = saisir("Choix (1-3) : ")
    severites = {"1": SeveriteIncident.MINEURE, "2": SeveriteIncident.MAJEURE, "3": SeveriteIncident.CRITIQUE}
    severite = severites.get(choix)
    if severite is None:
        print("Choix invalide.")
        return

    incident = equipement.declarer_incident(description, severite)
    print(f"Incident déclaré : {incident} (id={incident.identifiant})")


def action_prendre_en_charge() -> None:
    site = choisir_site()
    if site is None:
        return
    equipement = choisir_equipement(site)
    if equipement is None:
        return
    incident_id = saisir("Identifiant de l'incident à prendre en charge : ")
    equipement.prendre_en_charge_incident(incident_id)
    print("Incident pris en charge.")


def action_resoudre_incident() -> None:
    site = choisir_site()
    if site is None:
        return
    equipement = choisir_equipement(site)
    if equipement is None:
        return
    incident_id = saisir("Identifiant de l'incident à résoudre : ")
    equipement.resoudre_incident(incident_id)
    print("Incident résolu.")


def action_rapport() -> None:
    if not parc.sites:
        print("Aucun site dans le parc.")
        return
    for rapport in parc.rapport_global():
        print(f"  - {rapport['site']} ({rapport['ville']}) : "
              f"{rapport['total_equipements']} équipement(s), "
              f"{rapport['actifs']} actif(s), {rapport['en_panne']} en panne")


def action_export_json() -> None:
    exporter_parc_json(parc, "data/parc.json")
    print("Parc exporté vers data/parc.json")


def action_import_json() -> None:
    global parc
    parc = importer_parc_json("data/parc.json")
    print(f"Parc rechargé : {parc}")


def action_export_csv() -> None:
    nb = exporter_incidents_csv(parc, "exports/incidents.csv")
    print(f"{nb} incident(s) exporté(s) vers exports/incidents.csv")


def action_sqlite() -> None:
    bdd = GestionnaireBaseDeDonnees("data/parc.db")
    bdd.synchroniser_depuis_parc(parc)
    print("Base SQLite synchronisée.")
    print("Équipements en panne par site :")
    for ligne in bdd.equipements_en_panne_par_site():
        print(f"   - {dict(ligne)}")
    print(f"Durée moyenne de résolution (h) : {bdd.duree_moyenne_resolution()}")


def action_alertes() -> None:
    seuil = int(saisir("Seuil d'incidents (ex: 0) : "))
    periode = int(saisir("Période en jours (ex: 30) : "))
    alertes = parc.alertes_seuil_incidents(seuil=seuil, periode_jours=periode)
    if not alertes:
        print("Aucune alerte.")
    for alerte in alertes:
        print(f"   ⚠️  {alerte['equipement']} ({alerte['ip']}, site {alerte['site']}) : "
              f"{alerte['nb_incidents']} incident(s) sur {periode} jours")


def action_charger_demo() -> None:
    """Charge un jeu de données de démonstration : 2 sites avec plusieurs équipements mixtes."""
    global parc
    if parc.sites:
        confirmation = saisir(
            "Le parc contient déjà des données. Les recharger écrasera tout. Continuer ? (o/n) : "
        )
        if confirmation.lower() != "o":
            print("Chargement annulé.")
            return
        parc = Parc("ISI Dakar")

    siege = Site("Siege", "Dakar")
    siege.ajouter_equipement(Routeur("routeur-siege-01", "10.0.0.1", debit_wan_mbps=200))
    siege.ajouter_equipement(Switch("switch-siege-01", "10.0.0.2", nb_ports=48))
    siege.ajouter_equipement(Firewall("firewall-siege-01", "10.0.0.3", niveau_securite="ELEVE"))
    siege.ajouter_equipement(PointAcces("ap-siege-01", "10.0.0.4", ssid="ISI-STAFF", max_clients=50))
    parc.ajouter_site(siege)

    annexe = Site("Annexe", "Thies")
    annexe.ajouter_equipement(Routeur("routeur-annexe-01", "10.0.1.1", debit_wan_mbps=100))
    annexe.ajouter_equipement(Switch("switch-annexe-01", "10.0.1.2", nb_ports=24))
    annexe.ajouter_equipement(Firewall("firewall-annexe-01", "10.0.1.3", niveau_securite="MOYEN"))
    parc.ajouter_site(annexe)

    routeur_siege = siege.get_equipement("10.0.0.1")
    incident_1 = routeur_siege.declarer_incident("Perte de connectivité WAN intermittente", SeveriteIncident.MAJEURE)
    routeur_siege.prendre_en_charge_incident(incident_1.identifiant)
    routeur_siege.resoudre_incident(incident_1.identifiant)

    switch_annexe = annexe.get_equipement("10.0.1.2")
    incident_2 = switch_annexe.declarer_incident("Port 12 en erreur (CRC)", SeveriteIncident.MINEURE)
    switch_annexe.prendre_en_charge_incident(incident_2.identifiant)

    firewall_siege = siege.get_equipement("10.0.0.3")
    firewall_siege.declarer_incident("Tentative d'intrusion détectée", SeveriteIncident.CRITIQUE)

    print("Jeu de données de démonstration chargé : 2 sites, 7 équipements, 3 incidents.")
    action_rapport()


MENU = """
========================================
  GESTION DE PARC INFORMATIQUE RESEAU
========================================
 1. Créer un site
 2. Ajouter un équipement à un site
 3. Déclarer un incident
 4. Prendre en charge un incident
 5. Résoudre un incident
 6. Afficher le rapport d'état du parc
 7. Exporter le parc en JSON
 8. Importer le parc depuis JSON
 9. Exporter les incidents en CSV
10. Synchroniser / interroger la base SQLite
11. Vérifier les alertes de seuil (bonus)
12. Charger un jeu de données de démonstration
 0. Quitter
========================================
"""

ACTIONS = {
    "1": action_creer_site,
    "2": action_ajouter_equipement,
    "3": action_declarer_incident,
    "4": action_prendre_en_charge,
    "5": action_resoudre_incident,
    "6": action_rapport,
    "7": action_export_json,
    "8": action_import_json,
    "9": action_export_csv,
    "10": action_sqlite,
    "11": action_alertes,
    "12": action_charger_demo,
}


def main() -> None:
    configurer_logging()
    while True:
        print(MENU)
        choix = saisir("Votre choix : ")
        if choix == "0":
            print("Au revoir.")
            break
        action = ACTIONS.get(choix)
        if action is None:
            print("Choix invalide, réessayez.")
            continue
        try:
            action()
        except ParcInformatiqueError as erreur:
            print(f"Erreur : {erreur}")
        except ValueError:
            print("Valeur numérique attendue, réessayez.")


if __name__ == "__main__":
    main()
