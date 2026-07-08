"""Classe Switch, héritant de EquipementBase."""

from models.equipement_base import EquipementBase
from models.enums import TypeEquipement, EtatEquipement
from exceptions import ValidationDonneesError


class Switch(EquipementBase):
    """Commutateur réseau, avec un nombre de ports et gestion des VLANs."""

    def __init__(self, nom: str, ip: str, nb_ports: int,
                 etat: EtatEquipement = EtatEquipement.ACTIF) -> None:
        super().__init__(nom, ip, TypeEquipement.SWITCH, etat)
        if nb_ports <= 0:
            raise ValidationDonneesError("nb_ports", nb_ports, "doit être strictement positif.")
        self.nb_ports: int = nb_ports
        self.vlans: dict[int, str] = {}

    def ping(self) -> bool:
        return self.etat == EtatEquipement.ACTIF

    def configurer(self, **parametres) -> None:
        """Configure un VLAN : configurer(vlan_id=10, nom_vlan='Administration')."""
        vlan_id = parametres.get("vlan_id")
        nom_vlan = parametres.get("nom_vlan")
        if vlan_id is None or not nom_vlan:
            raise ValidationDonneesError("parametres", parametres, "vlan_id et nom_vlan sont requis.")
        if not (1 <= vlan_id <= 4094):
            raise ValidationDonneesError("vlan_id", vlan_id, "doit être compris entre 1 et 4094.")
        self.vlans[vlan_id] = nom_vlan

    def to_dict(self) -> dict:
        base = super().to_dict()
        base["nb_ports"] = self.nb_ports
        base["vlans"] = self.vlans
        return base
