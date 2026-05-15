from django.shortcuts import render

# Create your views here.
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Target, ScrapingHistory

@login_required
def dashboard(request):
    """
    Récupère les statistiques et les derniers changements 
    pour les afficher sur le tableau de bord.
    """
    # 1. Compter le nombre total de cibles créées
    total_targets = Target.objects.count()

    # 2. Récupérer les 10 dernières analyses, de la plus récente à la plus ancienne
    # On utilise select_related pour optimiser la requête SQL (jointure)
    recent_changes = ScrapingHistory.objects.select_related('target').order_by('-created_at')[:10]
    
    context = {
        'total_targets': total_targets,
        'recent_changes': recent_changes,
    }
    
    return render(request, 'tracker/dashboard.html', context)