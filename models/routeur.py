"""Classe Routeur, héritant de EquipementBase."""

from models.equipement_base import EquipementBase
from models.enums import TypeEquipement, EtatEquipement
from exceptions import ValidationDonneesError


class Routeur(EquipementBase):
    """Routeur réseau, avec une table de routage et un débit WAN."""

    def __init__(self, nom: str, ip: str, debit_wan_mbps: int,
                 etat: EtatEquipement = EtatEquipement.ACTIF) -> None:
        super().__init__(nom, ip, TypeEquipement.ROUTEUR, etat)
        if debit_wan_mbps <= 0:
            raise ValidationDonneesError("debit_wan_mbps", debit_wan_mbps, "doit être strictement positif.")
        self.debit_wan_mbps: int = debit_wan_mbps
        self.table_routage: dict[str, str] = {}

    def ping(self) -> bool:
        return self.etat == EtatEquipement.ACTIF

    def configurer(self, **parametres) -> None:
        """Configure une route statique : configurer(destination='0.0.0.0/0', passerelle='192.168.1.1')."""
        destination = parametres.get("destination")
        passerelle = parametres.get("passerelle")
        if not destination or not passerelle:
            raise ValidationDonneesError("parametres", parametres, "destination et passerelle sont requis.")
        self.table_routage[destination] = passerelle

    def to_dict(self) -> dict:
        base = super().to_dict()
        base["debit_wan_mbps"] = self.debit_wan_mbps
        base["table_routage"] = self.table_routage
        return base
