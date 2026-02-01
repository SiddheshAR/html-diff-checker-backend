from django.contrib import admin
from .models import HTMLSnapshot
# Register your models here.

@admin.register(HTMLSnapshot)
class HTMLSnapshotAdmin(admin.ModelAdmin):
    list_display = ['id', 'url', 'captured_at']
    list_filter = ['captured_at']
    search_fields = ['url']