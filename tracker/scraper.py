import requests
from bs4 import BeautifulSoup
from .models import Target, ScrapingHistory, SystemLog

def scrape_target_element(url, element_selector):
    # En-têtes HTTP ultra-complets pour simuler un vrai navigateur humain
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
        'Accept-Language': 'fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
    }
    
    try:
        # Ajout d'un timeout de 15s pour éviter que le dashboard ne fige
        response = requests.get(url, headers=headers, timeout=15)
        
        # Interception spécifique des erreurs de blocage (Anti-Bot)
        if response.status_code == 403:
            return None, "Accès refusé (Pare-feu / Anti-Bot détecté)"
            
        response.raise_for_status() 
        soup = BeautifulSoup(response.text, 'html.parser')
        element = soup.select_one(element_selector)
        
        if element:
            # Nettoyage du texte récupéré
            return element.text.strip(), None
            
        return None, "Sélecteur CSS introuvable ou contenu dynamique (JavaScript)"
        
    except requests.exceptions.Timeout:
        return None, "Délai d'attente dépassé (Site trop lent)"
    except Exception as e:
        return None, f"Erreur technique: {str(e)}"


def monitor_target(target):
    """
    Récupère la nouvelle valeur, la compare à l'ancienne et enregistre le résultat.
    """
    new_value, error = scrape_target_element(target.url, target.element_selector)

    # 1. GESTION DES ERREURS VISIBLE SUR LE DASHBOARD
    if error:
        # Log technique
        SystemLog.objects.create(
            log_type='SCRAPING_FAIL',
            description=f"Échec pour {target.name}: {error}"
        )
        # NOUVEAUTÉ : On affiche l'erreur dans le tableau de bord pour alerter l'Admin
        ScrapingHistory.objects.create(
            target=target,
            old_value="Erreur",
            new_value=error[:255],
            status="Échec de connexion"
        )
        return

    # 2. TRAITEMENT NORMAL SI SUCCÈS
    # On récupère la dernière vraie analyse (en ignorant les erreurs précédentes)
    last_history = ScrapingHistory.objects.filter(target=target).exclude(status="Échec de connexion").last()
    old_value = last_history.new_value if last_history else None

    # Comparaison des données
    if new_value != old_value:
        status = "Changement détecté" if old_value is not None else "Première analyse"
        
        # Création de l'historique 
        ScrapingHistory.objects.create(
            target=target,
            old_value=old_value,
            new_value=new_value[:255], # Sécurité: on tronque à 255 caractères max
            status=status
        )
        
        # Log de l'exécution réussie
        SystemLog.objects.create(
            log_type='AUTO_EXECUTION',
            description=f"Changement détecté pour {target.name}"
        )
    else:
        # Affichage dans la console du serveur pour prouver que le robot travaille
        print(f"[{target.name}] Vérifié : Aucun changement.")