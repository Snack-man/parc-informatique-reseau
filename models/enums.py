"""
Énumérations utilisées dans le projet de gestion de parc informatique réseau.
"""

from enum import Enum


class TypeEquipement(Enum):
    """Types d'équipements réseau gérés par le parc."""
    ROUTEUR = "ROUTEUR"
    SWITCH = "SWITCH"
    FIREWALL = "FIREWALL"
    POINT_ACCES = "POINT_ACCES"


class EtatEquipement(Enum):
    """États possibles d'un équipement réseau."""
    ACTIF = "ACTIF"
    INACTIF = "INACTIF"
    EN_PANNE = "EN_PANNE"
    MAINTENANCE = "MAINTENANCE"


class SeveriteIncident(Enum):
    """Niveau de gravité d'un incident technique."""
    MINEURE = "MINEURE"
    MAJEURE = "MAJEURE"
    CRITIQUE = "CRITIQUE"


class StatutIncident(Enum):
    """Statut de traitement d'un incident."""
    OUVERT = "OUVERT"
    EN_COURS = "EN_COURS"
    RESOLU = "RESOLU"
