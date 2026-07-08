"""
Classe Incident : représente un incident technique lié à un équipement.

Un Incident n'a de sens que rattaché à un équipement qui l'a créé (composition) :
il ne peut pas exister indépendamment d'un équipement.
"""

from __future__ import annotations
from datetime import datetime
import uuid

from models.enums import SeveriteIncident, StatutIncident
from exceptions import IncidentInvalideError


class Incident:
    """Représente un incident technique sur un équipement réseau."""

    def __init__(self, equipement_ip: str, description: str, severite: SeveriteIncident) -> None:
        self.identifiant: str = str(uuid.uuid4())[:8]
        self.equipement_ip: str = equipement_ip
        self.description: str = description
        self.severite: SeveriteIncident = severite
        self.statut: StatutIncident = StatutIncident.OUVERT
        self.date_creation: datetime = datetime.now()
        self.date_prise_en_charge: datetime | None = None
        self.date_resolution: datetime | None = None

    def prendre_en_charge(self) -> None:
        """Fait passer l'incident de OUVERT à EN_COURS (début de traitement)."""
        if self.statut != StatutIncident.OUVERT:
            raise IncidentInvalideError(
                f"L'incident {self.identifiant} ne peut être pris en charge que s'il est OUVERT "
                f"(statut actuel : {self.statut.value})."
            )
        self.statut = StatutIncident.EN_COURS
        self.date_prise_en_charge = datetime.now()

    def resoudre(self) -> None:
        """Marque l'incident comme résolu. L'incident doit avoir été pris en charge au préalable."""
        if self.statut == StatutIncident.RESOLU:
            raise IncidentInvalideError(f"L'incident {self.identifiant} est déjà résolu.")
        if self.statut == StatutIncident.OUVERT:
            raise IncidentInvalideError(
                f"L'incident {self.identifiant} doit d'abord être pris en charge "
                f"(prendre_en_charge()) avant d'être résolu."
            )
        self.statut = StatutIncident.RESOLU
        self.date_resolution = datetime.now()

    def est_resolu(self) -> bool:
        return self.statut == StatutIncident.RESOLU

    def duree_resolution_heures(self) -> float | None:
        """Durée de résolution en heures, ou None si non résolu."""
        if self.date_resolution is None:
            return None
        delta = self.date_resolution - self.date_creation
        return round(delta.total_seconds() / 3600, 2)

    def to_dict(self) -> dict:
        return {
            "identifiant": self.identifiant,
            "equipement_ip": self.equipement_ip,
            "description": self.description,
            "severite": self.severite.value,
            "statut": self.statut.value,
            "date_creation": self.date_creation.isoformat(),
            "date_prise_en_charge": self.date_prise_en_charge.isoformat() if self.date_prise_en_charge else None,
            "date_resolution": self.date_resolution.isoformat() if self.date_resolution else None,
        }

    def __repr__(self) -> str:
        return f"<Incident {self.identifiant} [{self.severite.value}/{self.statut.value}]>"
