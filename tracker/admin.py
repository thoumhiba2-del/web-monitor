from django.contrib import admin
from .models import Target, ScrapingHistory, SystemLog

@admin.register(Target)
class TargetAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'created_at')

@admin.register(ScrapingHistory)
class ScrapingHistoryAdmin(admin.ModelAdmin):
    list_display = ('target', 'status', 'created_at')
    list_filter = ('status', 'target')

@admin.register(SystemLog)
class SystemLogAdmin(admin.ModelAdmin):
    list_display = ('log_type', 'description', 'created_at')