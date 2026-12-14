from ..models.candidature import Candidature
from ..models.offre import Offre
from ..models.etudiant import Etudiant
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpRequest, HttpResponse
from django.core.exceptions import PermissionDenied
from ..form import CandidatureForm, TraitementCandidatureForm
from django.contrib.auth.decorators import login_required,permission_required

@login_required
def traiter_candidature(request:HttpRequest, candidature_id:int)->HttpResponse:
        user = request.user
        candidature = get_object_or_404(Candidature,pk=candidature_id)

        if not candidature.offre.entreprise.tuteur_entreprise.filter(user=user).exists():
            raise PermissionDenied


        if request.method == "POST":
                form = TraitementCandidatureForm(request.POST, instance=candidature)
                if form.is_valid():
                    form.save()

        return redirect("stages:detail_offre", pk=candidature.offre_id)   






# def traiter_candidature(request: HttpRequest, candidature_id):
#     candidature = get_object_or_404(Candidature, pk=candidature_id)

#     print("ariveerrr")
#     if request.method == "POST":
#         form = TraitementCandidatureForm(request.POST, instance=candidature)
#         if form.is_valid():
#             # candidature.statut = "en_attente"
#             form.save()
#             return render(
#                 request,
#                 "stages/detail_offre.html",
#                 {"offre": candidature.offre_id},
#             )

#     print(candidature.offre_id)
#     return redirect("stages:detail_offre", id=candidature.offre_id)


def detail_candidature(request: HttpRequest, candidature_id):
    candidature = get_object_or_404(Candidature, pk=candidature_id)
    return render(
        request,
        "stages/detail_candidature.html",
        {"candidature": candidature},
    )

@login_required
@permission_required("stages.add_candidature",raise_exception=True)

def candidature(request: HttpRequest, offre_id):
    offre = get_object_or_404(Offre, pk=offre_id)
    etudiant = get_object_or_404(Etudiant,user=request.user)

    if request.method == "POST":
        form = CandidatureForm(request.POST)

        if form.is_valid():
            existing = Candidature.objects.filter(
                etudiant=etudiant, offre=offre
            ).first()

            if existing:
                # Option A : rediriger vers la candidature existante
                return redirect("stages:detail_candidature", candidature_id=existing.id)
                # Option B : afficher un message d'erreur
                # messages.error(request, "Cet étudiant a déjà postulé à cette offre.")
            else:
                candidature = form.save(commit=False)
                candidature.etudiant = etudiant
                candidature.offre = offre
                candidature.save()
                return redirect("stages:detail_candidature", candidature_id=candidature.id)
    else:
        # objet du form
        form = CandidatureForm()

    print(offre)
    print(etudiant)
    return render(
        request,
        "stages/candidature.html",
        {"offre": offre, "etudiant": etudiant, "form": form},
    )
