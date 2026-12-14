from datetime import date
import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.contrib.auth.models import Group,Permission,User
from stages.models import Candidature, Entreprise, Etudiant, Offre,TuteurEntreprise

User = get_user_model()

@pytest.fixture
def entreprise(db):
        return Entreprise.objects.create(nom="Entreprise Test")


@pytest.fixture
def offre(db,entreprise):

    return Offre.objects.create(
        titre="Stage Développeur Web",
        Description="Développement d'une application avec Django.",
        Date_debut=date(2026, 6, 1),
        Date_fin=date(2026, 8, 31),
        Nb_places=2,
        entreprise=entreprise,
    )



@pytest.fixture
def groupe_etudiant(db):
     groupe = Group.objects.create(name="etudiants")
     groupe.permissions.set([Permission.objects.get(codename="add_candidature")])
     return groupe



@pytest.fixture
def etudiants(db,groupe_etudiant):
    user = User.objects.create_user(
        username="etudiant1",
        password="password123",
    )
    etudiants=[]
    for numero,(prenom,nom,sexe) in enumerate(
         [
              ("afi","mansah","F"),
              ("kodjo","ablavie","M")
         ]
    ):
        etudiants.append(Etudiant.objects.create(
            user=user,
            nom="Dupont",
            prenom="Jean",
            date_naissance=date(2003, 5, 15),
            matricule="ETU-2026-001",
            promotion=2026,
        ))
        groupe_etudiant.user_set.set(etudiant.user for etudiant in etudiants)
        return etudiants


@pytest.fixture
def tuteur(db,entreprise):
    user = User.objects.create_user(username="tuteur1")
    tuteur = TuteurEntreprise.objects.create(
        entreprise=entreprise,
        user=user,
        nom="Martin",
        prenom="Paul",
        sexe="M",
        date_naissance=date(1985, 4, 10),
        email='rahmattchadjiro@gmail.com',
    )
    tuteur.save()
    return tuteur




@pytest.fixture
def tuteur_concurent(db,entreprise):
    entreprise_concurente = Entreprise.objects.create(
                 nom="kara numerique",
                 ville = "kara",
                 secteur = "Service informatique",
                 contact = "contact@kara-numerique.exemple",
    )

    user = User.objects.create_user(username="Super tuteur concurent")
    tuteur = TuteurEntreprise.objects.create(
        entreprise = entreprise_concurente,
        user=user,
        nom="Martin",
        prenom="Paul",
        sexe="M",
        date_naissance=date(1985, 4, 10),
        email='rahmattchadjiro@gmail.com'
    )
    tuteur.save()
    return tuteur




def test_un_anonyme_est_renvoyer_a_la_connexion(client, offre, etudiants):
    etudiant = etudiants[0]
    url = reverse("stages:candidature", args=[offre.pk])
    response = client.post(url,data={"date_depot":"2004-09-12"})
    # print(response.text)

    assert response.status_code == 302
    assert response.headers["Location"].startswith("/accounts/login/")
    assert not Candidature.objects.exists()


def test_un_etudiant_candidate_en_son_propre_nom(client,offre,etudiants):
    etudiant = etudiants[0]
    client.force_login(etudiant.user)
    response = client.post(
        reverse("stages:candidature",args=[offre.pk]),data={"date_depot":"2004-12-12"}
    )
    assert Candidature.objects.get().etudiant == etudiant




def test_tuteur_ne_pas_candidater(client,offre,tuteur):
    client.force_login(tuteur.user)
    response = client.post(
        reverse("stages:candidature",args=[offre.pk]),data={"date_depot":"2004-12-12"}
    )
    assert response.status_code == 403


def test_un_tuteur_peut_approuver_une_candidature(client,tuteur,etudiants,offre):
     candidature = Candidature.objects.create(
          etudiant=etudiants[0],
          offre=offre,
    )
     client.force_login(tuteur.user)
     response = client.post(
           reverse("stages:traiter_candidature",args=[candidature.pk]),
        {"statut":"accepte"}
    )

     assert response.status_code == 302



def test_un_tuteur_ne_peut_pas_approuver_une_candidature(client,tuteur_concurent,etudiants,offre):
     candidature = Candidature.objects.create(
          etudiant=etudiants[0],
          offre=offre,
     )
     client.force_login(tuteur_concurent.user)
     response = client.post(
           reverse("stages:traiter_candidature",args=[candidature.pk]),
        {"statut":"accepte"}
    )

     assert response.status_code == 403


def test_inconnue_ne_peut_pas_changer_le_candidature(client,etudiants,offre):
       candidature = Candidature.objects.create(
                 etudiant=etudiants[0],
                 offre=offre,
            )
       
       ancien_statut = candidature.statut
       response = client.post(
             reverse("stages:traiter_candidature",args=[candidature.pk]),
         {"statut":"accepte"}
     )
       # un visiteur non connecte est redirige vers la connexion (pas d'erreur 500)
       assert response.status_code == 302
       assert response.headers["Location"].startswith("/accounts/login/")
       # le statut de la candidature n'a pas change
       candidature.refresh_from_db()
       assert candidature.statut == ancien_statut
       assert candidature.statut == "en_attente"



def test_un_etudiant_connecte_qui_tente_de_changer_une_candidature_recoit_403(client,etudiants,offre):
       # un etudiant connecte n'a pas le droit de traiter une candidature
       client.force_login(etudiants[0].user)
       candidature = Candidature.objects.create(
                 etudiant=etudiants[0],
                 offre=offre,
            )
       ancien_statut = candidature.statut
       response = client.post(
             reverse("stages:traiter_candidature",args=[candidature.pk]),
         {"statut":"accepte"}
     )
       # on attend une 403 (interdit) et non une 404 ou une 500
       assert response.status_code == 403
       # le statut n'a pas change
       candidature.refresh_from_db()
       assert candidature.statut == ancien_statut
       assert candidature.statut == "en_attente"







       