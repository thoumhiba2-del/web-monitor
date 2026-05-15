from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from .scraper import monitor_target
from .models import Target

def start():
    """
    Initialise et lance le planificateur de tâches.
    """
    scheduler = BackgroundScheduler()
    
    # On définit la tâche : monitor_all_targets
    def monitor_all_targets():
        targets = Target.objects.all()
        for target in targets:
            monitor_target(target)
            print(f"[{datetime.now()}] Surveillance automatique exécutée pour : {target.name}")

    # On programme l'exécution toutes les 10 minutes (tu peux ajuster le délai)
    scheduler.add_job(monitor_all_targets, 'interval', minutes=10)
    scheduler.start()