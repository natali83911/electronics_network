from django.contrib import admin
from django.utils.html import format_html

from .models import Contact, Product, Supplier


class CityFilter(admin.SimpleListFilter):
    """Класс для фильтрации по городу"""

    title = "Город"
    parameter_name = "city"

    def lookups(self, request, model_admin):
        """получаем все города поставщика"""
        cities = Contact.objects.values_list("city", flat=True).distinct()
        return [(city, city) for city in cities]

    def queryset(self, request, queryset):
        """фильтр по выбраному городу"""
        if self.value():
            return queryset.filter(contact__city=self.value())
        return queryset


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    """Админ панель контактов"""

    list_display = ("id", "email", "country", "city", "street", "house_number")
    list_display_links = ("id", "email")
    search_fields = ("email", "country", "city")
    list_filter = ("country", "city")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Админ панель продуктов"""

    list_display = ("id", "name", "model", "release_date")
    list_display_links = ("id", "name")
    search_fields = ("name", "model")
    list_filter = ("release_date",)


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    """админ панель для звеньев цепи поставок"""

    list_display = (
        "name",
        "get_type_display",
        "get_level_display",
        "contact_city",
        "contact_country",
        "supplier_link",
        "debt",
        "created_at",
    )

    list_filter = ("type", "level", CityFilter)
    search_fields = ("name",)
    actions = ["clear_debt"]

    def contact_city(self, obj):
        return obj.contact.city if obj.contact else "_"

    contact_city.short_description = "Город"

    def contact_country(self, obj):
        return obj.contact.country if obj.contact else "_"

    contact_country.short_description = "Страна"

    def get_level_display(self, obj):
        return f"Уровень {obj.level}"

    get_level_display.short_description = "Уровень"

    def supplier_link(self, obj):
        if obj.supplier:
            url = f"/admin/suppliers/supplier/{obj.supplier.id}/change/"
            return format_html('<a href="{}">{}</a>', url, obj.supplier.name)
        return "Нет поставщика"

    supplier_link.short_description = "поставщик"

    def clear_debt(self, request, queryset):
        updated = queryset.update(debt=0.00)
        self.message_user(request, f"Задолженность удалена для {updated} обьектов")

    clear_debt.short_description = "Очистить задолженость перед поставщиком"

    actions = ["clear_debt"]
