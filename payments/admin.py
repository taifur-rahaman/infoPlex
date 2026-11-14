from django.contrib import admin, messages
from django.utils.html import format_html

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "status_badge", "user", "course", "amount", "bkash_number", "trx_id", "created_at"]
    list_filter = ["status", "course"]
    search_fields = ["trx_id", "bkash_number", "user__email"]
    readonly_fields = ["user", "course", "amount", "bkash_number", "trx_id", "created_at", "reviewed_at"]
    fields = readonly_fields[:5] + ["status", "admin_note", "created_at", "reviewed_at"]
    actions = ["approve_orders", "reject_orders"]

    @admin.display(description="Status", ordering="status")
    def status_badge(self, obj):
        colors = {"pending": "#f59e0b", "approved": "#10b981", "rejected": "#ef4444"}
        return format_html(
            '<b style="color:{}">{}</b>', colors.get(obj.status, "#888"), obj.get_status_display()
        )

    @admin.action(description="✅ Approve selected orders (unlock the course)")
    def approve_orders(self, request, queryset):
        count = 0
        for order in queryset.exclude(status=Order.Status.APPROVED):
            order.approve()
            count += 1
        self.message_user(request, f"Approved {count} order(s). Students now have access.", messages.SUCCESS)

    @admin.action(description="❌ Reject selected orders")
    def reject_orders(self, request, queryset):
        count = queryset.filter(status=Order.Status.PENDING).count()
        for order in queryset.filter(status=Order.Status.PENDING):
            order.reject("Payment could not be verified. Please contact us.")
        self.message_user(request, f"Rejected {count} order(s).", messages.WARNING)

    def save_model(self, request, obj, form, change):
        # Changing the status by hand in the form works the same as the actions.
        super().save_model(request, obj, form, change)
        if change and "status" in form.changed_data:
            if obj.status == Order.Status.APPROVED:
                obj.approve()
            elif obj.status == Order.Status.REJECTED:
                obj.reject()
