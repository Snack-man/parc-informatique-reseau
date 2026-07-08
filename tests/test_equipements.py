"""Tests unitaires de base sur les équipements, sites et incidents."""

import unittest

from models.routeur import Routeur
from models.switch import Switch
from models.site import Site
from models.enums import EtatEquipement, SeveriteIncident
from exceptions import ValidationDonneesError, EtatInvalideError, EquipementIntrouvableError, IncidentInvalideError


class TestRouteur(unittest.TestCase):

    def test_creation_valide(self):
        routeur = Routeur("routeur-test", "192.168.1.1", debit_wan_mbps=100)
        self.assertEqual(routeur.etat, EtatEquipement.ACTIF)
        self.assertTrue(routeur.ping())

    def test_ip_invalide_leve_exception(self):
        with self.assertRaises(ValidationDonneesError):
            Routeur("routeur-test", "adresse-invalide", debit_wan_mbps=100)

    def test_debit_negatif_leve_exception(self):
        with self.assertRaises(ValidationDonneesError):
            Routeur("routeur-test", "192.168.1.1", debit_wan_mbps=-10)

    def test_configurer_route_statique(self):
        routeur = Routeur("routeur-test", "192.168.1.1", debit_wan_mbps=100)
        routeur.configurer(destination="0.0.0.0/0", passerelle="192.168.1.254")
        self.assertEqual(routeur.table_routage["0.0.0.0/0"], "192.168.1.254")


class TestIncidentsEtEtats(unittest.TestCase):

    def test_declarer_incident_passe_en_panne(self):
        switch = Switch("switch-test", "192.168.1.2", nb_ports=24)
        switch.declarer_incident("Port en erreur", SeveriteIncident.MINEURE)
        self.assertEqual(switch.etat, EtatEquipement.EN_PANNE)

    def test_impossible_forcer_actif_avec_incident_non_resolu(self):
        switch = Switch("switch-test", "192.168.1.2", nb_ports=24)
        switch.declarer_incident("Port en erreur", SeveriteIncident.MINEURE)
        with self.assertRaises(EtatInvalideError):
            switch.changer_etat(EtatEquipement.ACTIF)

    def test_resolution_incident_repasse_actif(self):
        switch = Switch("switch-test", "192.168.1.2", nb_ports=24)
        incident = switch.declarer_incident("Port en erreur", SeveriteIncident.MINEURE)
        switch.prendre_en_charge_incident(incident.identifiant)
        switch.resoudre_incident(incident.identifiant)
        self.assertEqual(switch.etat, EtatEquipement.ACTIF)

    def test_resolution_sans_prise_en_charge_leve_exception(self):
        switch = Switch("switch-test", "192.168.1.2", nb_ports=24)
        incident = switch.declarer_incident("Port en erreur", SeveriteIncident.MINEURE)
        with self.assertRaises(IncidentInvalideError):
            switch.resoudre_incident(incident.identifiant)

    def test_cycle_complet_ouvert_en_cours_resolu(self):
        switch = Switch("switch-test", "192.168.1.2", nb_ports=24)
        incident = switch.declarer_incident("Port en erreur", SeveriteIncident.MINEURE)
        self.assertEqual(incident.statut.value, "OUVERT")
        switch.prendre_en_charge_incident(incident.identifiant)
        self.assertEqual(incident.statut.value, "EN_COURS")
        switch.resoudre_incident(incident.identifiant)
        self.assertEqual(incident.statut.value, "RESOLU")

    def test_depassement_seuil_incidents(self):
        switch = Switch("switch-test", "192.168.1.2", nb_ports=24)
        switch.declarer_incident("Incident 1", SeveriteIncident.MINEURE)
        self.assertTrue(switch.depasse_seuil_incidents(seuil=0, periode_jours=30))
        self.assertFalse(switch.depasse_seuil_incidents(seuil=5, periode_jours=30))


class TestSite(unittest.TestCase):

    def test_ajout_et_recuperation_equipement(self):
        site = Site("Siege", "Dakar")
        routeur = Routeur("routeur-test", "192.168.1.1", debit_wan_mbps=100)
        site.ajouter_equipement(routeur)
        self.assertIs(site.get_equipement("192.168.1.1"), routeur)

    def test_equipement_introuvable_leve_exception(self):
        site = Site("Siege", "Dakar")
        with self.assertRaises(EquipementIntrouvableError):
            site.get_equipement("10.0.0.99")

    def test_ip_dupliquee_refusee(self):
        site = Site("Siege", "Dakar")
        site.ajouter_equipement(Routeur("r1", "192.168.1.1", debit_wan_mbps=100))
        with self.assertRaises(ValidationDonneesError):
            site.ajouter_equipement(Switch("s1", "192.168.1.1", nb_ports=24))


if __name__ == "__main__":
    unittest.main()
