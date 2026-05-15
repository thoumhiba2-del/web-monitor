from django.apps import AppConfig

class TrackerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tracker'

    def ready(self):
        # On importe l'updater ici pour éviter les problèmes d'importation circulaire
        from . import updater
        updater.start()