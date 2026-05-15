from django.db import models
from django.contrib.auth.models import User

class Target(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='targets')
    name = models.CharField(max_length=100, help_text="Nom de la page à surveiller")
    url = models.URLField(help_text="URL cible")
    element_selector = models.CharField(max_length=255, help_text="Sélecteur HTML (ex: .price, #stock) de l'élément à surveiller")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.url}"

class ScrapingHistory(models.Model):
    target = models.ForeignKey(Target, on_delete=models.CASCADE, related_name='histories')
    old_value = models.TextField(blank=True, null=True)
    new_value = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=50) # Ex: 'Changement de prix', 'Modification de texte', 'Inchangé'
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Analyse de {self.target.name} le {self.created_at.strftime('%Y-%m-%d %H:%M')}"

class SystemLog(models.Model):
    LOG_TYPES = [
        ('LOGIN_SUCCESS', 'Succès de connexion'),
        ('SCRAPING_FAIL', 'Échecs de scraping'),
        ('HTTP_ERROR', 'Erreurs HTTP'),
        ('AUTO_EXECUTION', 'Historique des exécutions automatiques'),
    ]
    log_type = models.CharField(max_length=20, choices=LOG_TYPES)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.get_log_type_display()}] - {self.created_at.strftime('%Y-%m-%d %H:%M')}"