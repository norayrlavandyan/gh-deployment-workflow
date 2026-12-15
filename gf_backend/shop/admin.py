from django.contrib import admin
from django.utils.html import format_html

from .models import Order, OrderItem, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("thumb", "name", "category", "occasion", "price", "in_stock", "updated_at")
    list_filter = ("category", "occasion", "in_stock")
    search_fields = ("name", "description")
    list_editable = ("price", "in_stock")
    ordering = ("category", "name")

    @admin.display(description="Նկար")
    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:40px;border-radius:6px" />', obj.image.url)
        return obj.emoji


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "name", "price", "qty", "line_total")
    can_delete = False

    @admin.display(description="Գումար")
    def line_total(self, obj):
        return f"{obj.line_total} ֏"


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "receiver_name", "receiver_phone", "delivery_date", "total", "status", "created_at")
    list_filter = ("status", "payment_method", "delivery_date")
    search_fields = ("receiver_name", "receiver_phone", "address", "sender_phone")
    list_editable = ("status",)
    date_hierarchy = "created_at"
    inlines = [OrderItemInline]
    readonly_fields = ("subtotal", "delivery_fee", "total", "created_at", "updated_at")
    fieldsets = (
        ("Կարգավիճակ", {"fields": ("status",)}),
        ("Ստացող", {"fields": ("receiver_name", "receiver_phone", "sender_phone")}),
        ("Առաքում", {"fields": ("address", "delivery_date", "delivery_slot", "card_text")}),
        ("Վճարում", {"fields": ("payment_method", "subtotal", "delivery_fee", "total")}),
        ("Ամսաթվեր", {"fields": ("created_at", "updated_at")}),
    )
