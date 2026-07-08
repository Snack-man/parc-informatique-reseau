"""
Classe Site : représente un site physique de l'entreprise.

Relation d'AGRÉGATION : le Site reçoit des objets Equipement qui sont créés
en dehors de lui (par le code appelant), via ajouter_equipement(). Le Site
ne crée pas ses équipements et ne possède pas leur cycle de vie : un
équipement peut exister avant d'être rattaché à un site, ou être déplacé
d'un site à un autre.
"""

from __future__ import annotations
import logging
from typing import List

from models.equipement_base import EquipementBase
from models.enums import EtatEquipement
from exceptions import ValidationDonneesError, EquipementIntrouvableError

logger = logging.getLogger(__name__)


class Site:
    """Représente un site (agence, siège, etc.) hébergeant des équipements réseau."""

    def __init__(self, nom: str, ville: str) -> None:
        if not nom or not nom.strip():
            raise ValidationDonneesError("nom", nom, "le nom du site ne peut pas être vide.")
        self.nom: str = nom
        self.ville: str = ville
        self._equipements: List[EquipementBase] = []

    def ajouter_equipement(self, equipement: EquipementBase) -> None:
        """Rattache un équipement (créé indépendamment) à ce site — agrégation."""
        if not isinstance(equipement, EquipementBase):
            raise ValidationDonneesError("equipement", equipement, "doit être une instance de EquipementBase.")
        if any(e.ip == equipement.ip for e in self._equipements):
            raise ValidationDonneesError("equipement.ip", equipement.ip, "un équipement avec cette IP existe déjà sur ce site.")
        self._equipements.append(equipement)
        logger.info("Équipement %s rattaché au site %s", equipement.nom, self.nom)

    def retirer_equipement(self, ip: str) -> None:
        """Retire un équipement du site (l'objet continue d'exister ailleurs, agrégation oblige)."""
        equipement = self.get_equipement(ip)
        self._equipements.remove(equipement)

    def get_equipement(self, ip: str) -> EquipementBase:
        equipement = next((e for e in self._equipements if e.ip == ip), None)
        if equipement is None:
            raise EquipementIntrouvableError(ip)
        return equipement

    @property
    def equipements(self) -> List[EquipementBase]:
        return list(self._equipements)

    def equipements_en_panne(self) -> List[EquipementBase]:
        return [e for e in self._equipements if e.etat == EtatEquipement.EN_PANNE]

    def equipements_actifs(self) -> List[EquipementBase]:
        return [e for e in self._equipements if e.etat == EtatEquipement.ACTIF]

    def rapport_etat(self) -> dict:
        """Génère un rapport synthétique de l'état des équipements du site."""
        return {
            "site": self.nom,
            "ville": self.ville,
            "total_equipements": len(self._equipements),
            "actifs": len(self.equipements_actifs()),
            "en_panne": len(self.equipements_en_panne()),
        }

    def to_dict(self) -> dict:
        return {
            "nom": self.nom,
            "ville": self.ville,
            "equipements": [e.to_dict() for e in self._equipements],
        }

    def __repr__(self) -> str:
        return f"<Site {self.nom} ({self.ville}) - {len(self._equipements)} équipement(s)>"
