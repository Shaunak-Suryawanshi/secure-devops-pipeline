from django.contrib import admin
from .models import FailedLoginAttempt


@admin.register(FailedLoginAttempt)
class FailedLoginAttemptAdmin(admin.ModelAdmin):
    list_display = ['username', 'ip_address', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['username', 'ip_address']
    readonly_fields = ['timestamp']
