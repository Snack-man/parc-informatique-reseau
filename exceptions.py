"""
Exceptions personnalisées pour le domaine métier "parc informatique réseau".

Aucune de ces exceptions ne doit être remplacée par une exception générique :
elles portent un sens métier précis et doivent être levées explicitement
partout où une règle de gestion n'est pas respectée.
"""


class ParcInformatiqueError(Exception):
    """Exception de base pour toutes les erreurs métier du domaine."""
    pass


class EquipementIntrouvableError(ParcInformatiqueError):
    """Levée quand un équipement demandé n'existe pas dans un site ou le parc."""

    def __init__(self, identifiant: str):
        self.identifiant = identifiant
        super().__init__(f"Aucun équipement trouvé avec l'identifiant/IP '{identifiant}'.")


class EtatInvalideError(ParcInformatiqueError):
    """Levée quand une transition d'état demandée est incohérente."""

    def __init__(self, etat_actuel: str, etat_demande: str):
        self.etat_actuel = etat_actuel
        self.etat_demande = etat_demande
        super().__init__(
            f"Transition d'état invalide : impossible de passer de '{etat_actuel}' à '{etat_demande}'."
        )


class ValidationDonneesError(ParcInformatiqueError):
    """Levée quand une donnée fournie par l'utilisateur ne respecte pas les règles de validation."""

    def __init__(self, champ: str, valeur, raison: str):
        self.champ = champ
        self.valeur = valeur
        self.raison = raison
        super().__init__(f"Valeur invalide pour '{champ}' ({valeur!r}) : {raison}")


class IncidentInvalideError(ParcInformatiqueError):
    """Levée quand une opération sur un incident est incohérente
    (ex: résoudre un incident déjà résolu)."""

    def __init__(self, message: str):
        super().__init__(message)


class SiteInexistantError(ParcInformatiqueError):
    """Levée quand un site demandé n'existe pas dans le parc."""

    def __init__(self, nom_site: str):
        self.nom_site = nom_site
        super().__init__(f"Le site '{nom_site}' n'existe pas dans le parc.")
