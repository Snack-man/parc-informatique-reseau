"""Classe PointAcces (point d'accès WiFi), héritant de EquipementBase."""

from models.equipement_base import EquipementBase
from models.enums import TypeEquipement, EtatEquipement
from exceptions import ValidationDonneesError


class PointAcces(EquipementBase):
    """Point d'accès WiFi, avec un SSID et un nombre max de clients connectés."""

    def __init__(self, nom: str, ip: str, ssid: str, max_clients: int,
                 etat: EtatEquipement = EtatEquipement.ACTIF) -> None:
        super().__init__(nom, ip, TypeEquipement.POINT_ACCES, etat)
        if not ssid:
            raise ValidationDonneesError("ssid", ssid, "le SSID ne peut pas être vide.")
        if max_clients <= 0:
            raise ValidationDonneesError("max_clients", max_clients, "doit être strictement positif.")
        self.ssid: str = ssid
        self.max_clients: int = max_clients
        self.clients_connectes: int = 0

    def ping(self) -> bool:
        return self.etat == EtatEquipement.ACTIF

    def configurer(self, **parametres) -> None:
        """Change le SSID diffusé : configurer(ssid='ISI-DAKAR-STAFF')."""
        ssid = parametres.get("ssid")
        if not ssid:
            raise ValidationDonneesError("ssid", ssid, "un SSID valide est requis.")
        self.ssid = ssid

    def to_dict(self) -> dict:
        base = super().to_dict()
        base["ssid"] = self.ssid
        base["max_clients"] = self.max_clients
        base["clients_connectes"] = self.clients_connectes
        return base
