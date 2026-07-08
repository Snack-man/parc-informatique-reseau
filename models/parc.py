"""
Classe Parc : point d'entrée métier regroupant tous les sites de l'entreprise.
"""

from __future__ import annotations
import logging
from typing import List

from models.site import Site
from exceptions import SiteInexistantError, ValidationDonneesError

logger = logging.getLogger(__name__)


class Parc:
    """Regroupe l'ensemble des sites d'une entreprise."""

    def __init__(self, nom_entreprise: str) -> None:
        self.nom_entreprise: str = nom_entreprise
        self._sites: List[Site] = []

    def ajouter_site(self, site: Site) -> None:
        if any(s.nom == site.nom for s in self._sites):
            raise ValidationDonneesError("site.nom", site.nom, "un site avec ce nom existe déjà.")
        self._sites.append(site)
        logger.info("Site ajouté au parc : %s", site.nom)

    def get_site(self, nom: str) -> Site:
        site = next((s for s in self._sites if s.nom == nom), None)
        if site is None:
            raise SiteInexistantError(nom)
        return site

    @property
    def sites(self) -> List[Site]:
        return list(self._sites)

    def rapport_global(self) -> list[dict]:
        """Rapport d'état du parc, site par site."""
        return [site.rapport_etat() for site in self._sites]

    def to_dict(self) -> dict:
        return {
            "entreprise": self.nom_entreprise,
            "sites": [s.to_dict() for s in self._sites],
        }

    def __repr__(self) -> str:
        return f"<Parc {self.nom_entreprise} - {len(self._sites)} site(s)>"
