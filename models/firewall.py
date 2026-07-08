"""Classe Firewall, héritant de EquipementBase."""

from models.equipement_base import EquipementBase
from models.enums import TypeEquipement, EtatEquipement
from exceptions import ValidationDonneesError


class Firewall(EquipementBase):
    """Pare-feu réseau, avec une liste de règles de filtrage."""

    def __init__(self, nom: str, ip: str, niveau_securite: str,
                 etat: EtatEquipement = EtatEquipement.ACTIF) -> None:
        super().__init__(nom, ip, TypeEquipement.FIREWALL, etat)
        niveaux_valides = {"BAS", "MOYEN", "ELEVE"}
        if niveau_securite not in niveaux_valides:
            raise ValidationDonneesError("niveau_securite", niveau_securite, f"doit être l'un de {niveaux_valides}.")
        self.niveau_securite: str = niveau_securite
        self.regles: list[str] = []

    def ping(self) -> bool:
        return self.etat == EtatEquipement.ACTIF

    def configurer(self, **parametres) -> None:
        """Ajoute une règle de filtrage : configurer(regle='DENY 0.0.0.0/0:23')."""
        regle = parametres.get("regle")
        if not regle:
            raise ValidationDonneesError("regle", regle, "une règle de filtrage est requise.")
        self.regles.append(regle)

    def to_dict(self) -> dict:
        base = super().to_dict()
        base["niveau_securite"] = self.niveau_securite
        base["regles"] = self.regles
        return base
