from django.db import models
from .personne import Personne
from .competence import Competence
from django.contrib.auth.models import User
from django.conf import settings

class Etudiant(Personne):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,on_delete=models.PROTECT,null=False
    )
    matricule = models.CharField(max_length=100)
    promotion = models.PositiveIntegerField()
    competences = models.ManyToManyField(Competence, related_name="etudiants")
   

    class Meta(Personne.Meta):

        verbose_name = "Etudiant"
        verbose_name_plural = "Etudiants"
