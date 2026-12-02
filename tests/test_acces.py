from datetime import date
import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from stages.models import Candidature, Entreprise, Etudiant, Offre

User = get_user_model()


@pytest.fixture
def offre(db):
    entreprise = Entreprise.objects.create(nom="Entreprise Test")
    return Offre.objects.create(
        titre="Stage Développeur Web",
        Description="Développement d'une application avec Django.",
        Date_debut=date(2026, 6, 1),
        Date_fin=date(2026, 8, 31),
        Nb_places=2,
        entreprise=entreprise,
    )


@pytest.fixture
def etudiants(db):
    user = User.objects.create_user(
        username="etudiant1",
        password="password123",
    )
    etudiant = Etudiant.objects.create(
        user=user,
        nom="Dupont",
        prenom="Jean",
        date_naissance=date(2003, 5, 15),
        matricule="ETU-2026-001",
        promotion=2026,
    )
    return [etudiant]




def test_un_anonyme_est_renvoyer_a_la_connexion(client, offre, etudiants):
    etudiant = etudiants[0]
    url = reverse("stages:candidature", args=[offre.pk, etudiant.pk])
    response = client.post(url,data={"date_depot":"2004-09-12"})
    # print(response.text)

    assert response.status_code == 302
    assert response.headers["Location"].startswith("/accounts/login/")
    assert not Candidature.objects.exists()


def test_un_etudiant_candidate_en_son_propre_nom(client,offre,etudiants):
    etudiant = etudiants[0]
    client.force_login(etudiant.user)
    response = client.post(
        reverse("stages:candidature",args=[offre.pk])
    )
    assert Candidature.objects.get().etudiant == etudiant

