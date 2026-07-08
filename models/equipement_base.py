"""
Classe abstraite EquipementBase.

Impose un contrat commun à tous les équipements réseau via les méthodes
abstraites ping() et configurer(). Chaque équipement possède également
(composition) son propre historique d'incidents : c'est l'équipement lui-même
qui crée ses objets Incident, et leur cycle de vie est lié à celui de
l'équipement (si l'équipement est supprimé, ses incidents disparaissent avec lui).
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import List
import logging
import re

from models.enums import EtatEquipement, TypeEquipement, SeveriteIncident
from models.incident import Incident
from exceptions import ValidationDonneesError, EtatInvalideError, IncidentInvalideError

logger = logging.getLogger(__name__)

_IP_REGEX = re.compile(r"^(\d{1,3}\.){3}\d{1,3}$")


class EquipementBase(ABC):
    """Représente un équipement réseau générique.

    Attributes:
        nom: Nom d'usage de l'équipement (ex: "routeur-siege-01").
        ip: Adresse IPv4 de l'équipement.
        etat: État courant (EtatEquipement).
        type_equipement: Type d'équipement (TypeEquipement), fixé par les sous-classes.
    """

    def __init__(self, nom: str, ip: str, type_equipement: TypeEquipement,
                 etat: EtatEquipement = EtatEquipement.ACTIF) -> None:
        self._valider_nom(nom)
        self._valider_ip(ip)
        self.nom: str = nom
        self.ip: str = ip
        self.type_equipement: TypeEquipement = type_equipement
        self.etat: EtatEquipement = etat
        self._incidents: List[Incident] = []
        logger.info("Équipement créé : %s (%s) - %s", self.nom, self.ip, self.type_equipement.value)

    # ---- Validation ----
    @staticmethod
    def _valider_nom(nom: str) -> None:
        if not nom or not nom.strip():
            raise ValidationDonneesError("nom", nom, "le nom ne peut pas être vide.")

    @staticmethod
    def _valider_ip(ip: str) -> None:
        if not ip or not _IP_REGEX.match(ip):
            raise ValidationDonneesError("ip", ip, "l'adresse IP doit être au format IPv4 (ex: 192.168.1.1).")

    # ---- Méthodes abstraites (contrat imposé aux sous-classes) ----
    @abstractmethod
    def ping(self) -> bool:
        """Simule un test de connectivité vers l'équipement.

        Returns:
            True si l'équipement répond (état ACTIF), False sinon.
        """
        raise NotImplementedError

    @abstractmethod
    def configurer(self, **parametres) -> None:
        """Applique une configuration spécifique à l'équipement.

        Args:
            **parametres: paramètres de configuration propres à chaque type d'équipement.
        """
        raise NotImplementedError

    # ---- Gestion d'état ----
    def changer_etat(self, nouvel_etat: EtatEquipement) -> None:
        """Change l'état de l'équipement en validant la cohérence de la transition.

        Règle métier : on ne peut pas repasser un équipement à ACTIF tant qu'il
        lui reste des incidents non résolus (il faut passer par resoudre_incident()).
        """
        if not isinstance(nouvel_etat, EtatEquipement):
            raise ValidationDonneesError("nouvel_etat", nouvel_etat, "doit être une valeur de EtatEquipement.")
        incidents_non_resolus = any(not i.est_resolu() for i in self._incidents)
        if nouvel_etat == EtatEquipement.ACTIF and incidents_non_resolus:
            raise EtatInvalideError(self.etat.value, nouvel_etat.value)
        logger.info("Changement d'état de %s : %s -> %s", self.nom, self.etat.value, nouvel_etat.value)
        self.etat = nouvel_etat

    # ---- Composition : gestion des incidents ----
    def declarer_incident(self, description: str, severite: SeveriteIncident) -> Incident:
        """Crée et enregistre un nouvel incident sur cet équipement (composition)."""
        if not description or not description.strip():
            raise ValidationDonneesError("description", description, "la description d'un incident ne peut pas être vide.")
        incident = Incident(equipement_ip=self.ip, description=description, severite=severite)
        self._incidents.append(incident)
        self.changer_etat(EtatEquipement.EN_PANNE)
        logger.warning("Incident déclaré sur %s : %s (%s)", self.nom, description, severite.value)
        return incident

    def prendre_en_charge_incident(self, incident_id: str) -> None:
        """Marque un incident comme pris en charge (OUVERT -> EN_COURS)."""
        incident = next((i for i in self._incidents if i.identifiant == incident_id), None)
        if incident is None:
            raise IncidentInvalideError(f"Aucun incident '{incident_id}' trouvé sur {self.nom}.")
        incident.prendre_en_charge()
        logger.info("Incident %s pris en charge sur %s", incident_id, self.nom)

    def resoudre_incident(self, incident_id: str) -> None:
        """Marque un incident comme résolu et remet l'équipement en service si possible.

        L'incident doit avoir été pris en charge au préalable (voir prendre_en_charge_incident).
        """
        incident = next((i for i in self._incidents if i.identifiant == incident_id), None)
        if incident is None:
            raise IncidentInvalideError(f"Aucun incident '{incident_id}' trouvé sur {self.nom}.")
        incident.resoudre()
        if all(i.est_resolu() for i in self._incidents):
            self.changer_etat(EtatEquipement.ACTIF)
        logger.info("Incident %s résolu sur %s", incident_id, self.nom)

    @property
    def incidents(self) -> List[Incident]:
        """Retourne la liste (copie) des incidents de l'équipement."""
        return list(self._incidents)

    def nombre_incidents_periode(self, depuis: datetime, jusqua: datetime) -> int:
        """Compte les incidents déclarés dans une période donnée."""
        return sum(1 for i in self._incidents if depuis <= i.date_creation <= jusqua)

    def depasse_seuil_incidents(self, seuil: int, periode_jours: int = 30) -> bool:
        """BONUS : indique si l'équipement dépasse un seuil d'incidents sur une période glissante.

        Args:
            seuil: nombre d'incidents au-delà duquel une alerte doit être levée.
            periode_jours: taille de la fenêtre glissante en jours (30 par défaut).

        Returns:
            True si le nombre d'incidents déclarés sur la période dépasse le seuil.
        """
        if seuil < 0:
            raise ValidationDonneesError("seuil", seuil, "doit être positif ou nul.")
        maintenant = datetime.now()
        nb_incidents = self.nombre_incidents_periode(maintenant - timedelta(days=periode_jours), maintenant)
        depassement = nb_incidents > seuil
        if depassement:
            logger.warning(
                "ALERTE seuil dépassé sur %s : %d incident(s) sur les %d derniers jours (seuil=%d)",
                self.nom, nb_incidents, periode_jours, seuil,
            )
        return depassement

    # ---- Sérialisation ----
    def to_dict(self) -> dict:
        """Représentation dictionnaire de l'équipement, utilisée pour l'export JSON."""
        return {
            "nom": self.nom,
            "ip": self.ip,
            "type": self.type_equipement.value,
            "etat": self.etat.value,
            "incidents": [i.to_dict() for i in self._incidents],
        }

    def __repr__(self) -> str:
        return f"<{self.type_equipement.value} nom={self.nom} ip={self.ip} etat={self.etat.value}>"
