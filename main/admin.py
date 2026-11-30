from django.contrib import admin
from .models import Person, Device, AccessEvent, SupportCategory, SupportRequest


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "department", "is_active")
    list_filter = ("department", "is_active")
    search_fields = ("full_name", "department")


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "location", "is_online")
    list_filter = ("is_online",)
    search_fields = ("name", "location")


@admin.register(AccessEvent)
class AccessEventAdmin(admin.ModelAdmin):
    list_display = ("id", "person", "device", "timestamp", "is_granted")
    list_filter = ("is_granted", "device", "timestamp")
    search_fields = ("person__full_name", "device__name")
    readonly_fields = ("timestamp",)

@admin.register(SupportCategory)
class SupportCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(SupportRequest)
class SupportRequestAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "category", "status", "created_at", "updated_at")
    list_filter = ("category", "status")
    search_fields = ("title", "message")
    date_hierarchy = "created_at"
    list_per_page = 20
    readonly_fields = ("created_at", "updated_at")
    list_select_related = ("category",)


from .models import RequestAccess
@admin.register(RequestAccess)
class RequestAccessAdmin(admin.ModelAdmin):
    list_display = ("request", "user", "can_edit")
    list_filter = ("can_edit",)
