import requests
from bs4 import BeautifulSoup
from .models import Target, ScrapingHistory, SystemLog

def scrape_target_element(url, element_selector):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() 
        soup = BeautifulSoup(response.text, 'html.parser')
        element = soup.select_one(element_selector)
        
        if element:
            return element.text.strip(), None
        return None, "Élément introuvable"
    except Exception as e:
        return None, str(e)

def monitor_target(target):
    """
    Récupère la nouvelle valeur, la compare à l'ancienne et enregistre le résultat.
    """
    new_value, error = scrape_target_element(target.url, target.element_selector)

    if error:
        # Enregistre l'échec dans les logs du système [cite: 57, 58]
        SystemLog.objects.create(
            log_type='SCRAPING_FAIL',
            description=f"Échec pour {target.name}: {error}"
        )
        return

    # Récupérer la dernière analyse connue pour cette cible [cite: 51]
    last_history = ScrapingHistory.objects.filter(target=target).last()
    old_value = last_history.new_value if last_history else None

    # Comparaison des données [cite: 39]
    if new_value != old_value:
        status = "Changement détecté" if old_value is not None else "Première analyse"
        
        # Création de l'historique 
        ScrapingHistory.objects.create(
            target=target,
            old_value=old_value,
            new_value=new_value,
            status=status
        )
        
        # Log de l'exécution réussie [cite: 59]
        SystemLog.objects.create(
            log_type='AUTO_EXECUTION',
            description=f"Changement détecté pour {target.name}: '{old_value}' -> '{new_value}'"
        )
    else:
        # Optionnel : loguer que rien n'a changé
        print(f"Pas de changement pour {target.name}")