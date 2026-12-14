from django.db import models
from .personne import Personne
from .entreprise import Entreprise
from django.conf import settings


class TuteurEntreprise(Personne):
    user = models.OneToOneField(
            settings.AUTH_USER_MODEL,on_delete=models.PROTECT,null=True
    )

    entreprise = models.ForeignKey(
        Entreprise, on_delete=models.CASCADE, related_name="tuteur_entreprise"
    )

    class Meta(Personne.Meta):
        verbose_name = "TuteurEntreprise"
        verbose_name_plural = "TuteursEntreprise"
