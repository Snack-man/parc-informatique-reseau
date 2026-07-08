"""
Persistance JSON : export/import de l'état complet du parc (sites + équipements).
"""

from __future__ import annotations
import json
import logging
from pathlib import Path

from models.parc import Parc
from models.site import Site
from models.routeur import Routeur
from models.switch import Switch
from models.firewall import Firewall
from models.point_acces import PointAcces
from models.enums import EtatEquipement, TypeEquipement
from exceptions import ValidationDonneesError

logger = logging.getLogger(__name__)

_CLASSES_PAR_TYPE = {
    TypeEquipement.ROUTEUR.value: Routeur,
    TypeEquipement.SWITCH.value: Switch,
    TypeEquipement.FIREWALL.value: Firewall,
    TypeEquipement.POINT_ACCES.value: PointAcces,
}


def exporter_parc_json(parc: Parc, chemin: str) -> None:
    """Exporte l'état complet du parc vers un fichier JSON."""
    chemin_path = Path(chemin)
    chemin_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(chemin_path, "w", encoding="utf-8") as fichier:
            json.dump(parc.to_dict(), fichier, ensure_ascii=False, indent=2)
        logger.info("Parc exporté en JSON vers %s", chemin)
    except OSError as erreur:
        logger.error("Erreur lors de l'export JSON : %s", erreur)
        raise


def _reconstruire_equipement(data: dict):
    """Reconstruit un objet équipement concret à partir de son dictionnaire JSON."""
    type_eq = data.get("type")
    classe = _CLASSES_PAR_TYPE.get(type_eq)
    if classe is None:
        raise ValidationDonneesError("type", type_eq, "type d'équipement inconnu lors du rechargement JSON.")

    etat = EtatEquipement(data["etat"])
    if classe is Routeur:
        equipement = Routeur(data["nom"], data["ip"], data.get("debit_wan_mbps", 100), etat=EtatEquipement.ACTIF)
        equipement.table_routage = data.get("table_routage", {})
    elif classe is Switch:
        equipement = Switch(data["nom"], data["ip"], data.get("nb_ports", 24), etat=EtatEquipement.ACTIF)
        equipement.vlans = {int(k): v for k, v in data.get("vlans", {}).items()}
    elif classe is Firewall:
        equipement = Firewall(data["nom"], data["ip"], data.get("niveau_securite", "MOYEN"), etat=EtatEquipement.ACTIF)
        equipement.regles = data.get("regles", [])
    else:  # PointAcces
        equipement = PointAcces(
            data["nom"], data["ip"], data.get("ssid", "default"),
            data.get("max_clients", 30), etat=EtatEquipement.ACTIF,
        )
        equipement.clients_connectes = data.get("clients_connectes", 0)

    equipement.etat = etat  # on force l'état réel sans repasser par la validation de transition
    return equipement


def importer_parc_json(chemin: str) -> Parc:
    """Recharge un parc complet depuis un fichier JSON précédemment exporté."""
    try:
        with open(chemin, "r", encoding="utf-8") as fichier:
            data = json.load(fichier)
    except (OSError, json.JSONDecodeError) as erreur:
        logger.error("Erreur lors de l'import JSON : %s", erreur)
        raise

    parc = Parc(data["entreprise"])
    for site_data in data.get("sites", []):
        site = Site(site_data["nom"], site_data["ville"])
        for eq_data in site_data.get("equipements", []):
            site.ajouter_equipement(_reconstruire_equipement(eq_data))
        parc.ajouter_site(site)

    logger.info("Parc rechargé depuis %s (%d site(s))", chemin, len(parc.sites))
    return parc
