from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Target, ScrapingHistory
from .scraper import monitor_target  # <-- L'import doit toujours être en haut avec les autres !

@login_required
def dashboard(request):
    # On enlève le filtre. Maintenant, on compte TOUTES les cibles de la plateforme
    total_targets = Target.objects.count()
    
    # On récupère les 10 derniers changements globaux
    recent_changes = ScrapingHistory.objects.all().order_by('-created_at')[:10]
    
    context = {
        'total_targets': total_targets,
        'recent_changes': recent_changes,
    }
    return render(request, 'tracker/dashboard.html', context)
@login_required
def add_target(request):
    """
    Réceptionne les données du formulaire POST et crée une nouvelle cible.
    """
    if request.method == 'POST':
        # On récupère les données tapées dans le formulaire HTML
        name = request.POST.get('name')
        url = request.POST.get('url')
        selector = request.POST.get('element_selector')
        
        # On s'assure que tout est bien rempli
        if name and url and selector:
            Target.objects.create(
                user=request.user,
                name=name,
                url=url,
                element_selector=selector
            )
    # Une fois enregistré, on renvoie l'utilisateur sur son tableau de bord
    return redirect('dashboard')

@login_required
def force_scrape(request):
    """
    Déclenche immédiatement le scraping pour toutes les cibles enregistrées.
    """
    targets = Target.objects.filter(user=request.user) # Optimisation : on ne scrape que tes cibles
    for target in targets:
        monitor_target(target)
    
    # Une fois le scraping terminé, on recharge le dashboard avec les nouvelles données
    return redirect('dashboard')
from django.contrib.auth.models import User
from django.contrib.auth import login

def signup_view(request):
    """
    Gère la création de compte avec assignation dynamique du rôle.
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role')  # Récupère 'admin' ou 'user'
        
        if username and password and role:
            # 1. Création de l'utilisateur dans la table standard de Django
            user = User.objects.create_user(username=username, password=password)
            
            # 2. Assignation du rôle en fonction du choix
            if role == 'admin':
                user.is_staff = True  # Donne les droits d'administration pour notre UI
            user.save()
            
            # 3. Connexion automatique après l'inscription
            login(request, user)
            return redirect('dashboard')
            
    return render(request, 'tracker/signup.html')
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from django.http import HttpResponse

@login_required
def export_history_excel(request):
    """
    Génère un fichier Excel stylisé contenant l'historique de surveillance global.
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Historique d'Analyse"
    
    headers = ["Date d'analyse", "Nom de la Cible", "Ancienne Valeur", "Nouvelle Valeur", "Statut de Détection"]
    ws.append(headers)
    
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="003366", end_color="003366", fill_type="solid")
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    # ICI AUSSI : On extrait TOUTES les données pour le rapport
    records = ScrapingHistory.objects.all().order_by('-created_at')
    
    for record in records:
        date_str = record.created_at.strftime("%d/%m/%Y %H:%M") if record.created_at else "-"
        old_val = record.old_value if record.old_value else "-"
        ws.append([
            date_str,
            record.target.name,
            old_val,
            record.new_value,
            record.status
        ])
    
    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 3, 12)
        
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="rapport_surveillance_web.xlsx"'
    wb.save(response)
    
    return response