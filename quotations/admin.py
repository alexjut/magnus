from django.contrib import admin
from django_fsm import TransitionNotAllowed
from .models import Quotation

@admin.register(Quotation)
class QuotationAdmin(admin.ModelAdmin):
    list_display = ('reference', 'customer_name', 'status', 'total_amount', 'created_at')
    search_fields = ('reference', 'customer_name')
    list_filter = ('status', 'is_active')
    actions = ['mark_as_sent', 'mark_as_accepted', 'mark_as_rejected']

    def mark_as_sent(self, request, queryset):
        for quotation in queryset:
            try:
                quotation.send()
                quotation.save()
            except TransitionNotAllowed:
                self.message_user(request, f"Cannot transition {quotation.reference} to SENT", level='error')
    mark_as_sent.short_description = "Transition to SENT"
