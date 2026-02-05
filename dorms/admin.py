from django.contrib import admin
from .models import CustomUser, Dorm, DormImage
from django.contrib.auth.admin import UserAdmin

class DormImageInline(admin.TabularInline):
    model = DormImage
    extra = 1

class DormAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'price', 'location', 'availability', 'created_at')
    list_filter = ('availability', 'location')
    search_fields = ('name', 'location', 'owner__username')
    inlines = [DormImageInline]

admin.site.register(CustomUser, UserAdmin)
admin.site.register(Dorm, DormAdmin)
admin.site.register(DormImage)
