from django.contrib import admin

from .models import Company, KBEntry, QueryLog


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
	list_display = ('id', 'user', 'company_name', 'role', 'created_at')
	list_filter = ('role', 'created_at')
	search_fields = ('company_name', 'user__username', 'user__email', 'api_key')
	ordering = ('-created_at',)


@admin.register(KBEntry)
class KBEntryAdmin(admin.ModelAdmin):
	list_display = ('id', 'question', 'category', 'created_at')
	list_filter = ('category', 'created_at')
	search_fields = ('question', 'answer')
	ordering = ('-created_at',)


@admin.register(QueryLog)
class QueryLogAdmin(admin.ModelAdmin):
	list_display = ('id', 'company', 'search_term', 'results_count', 'queried_at')
	list_filter = ('queried_at', 'company')
	search_fields = ('search_term', 'company__company_name', 'company__user__username')
	autocomplete_fields = ('company',)
	ordering = ('-queried_at',)
