from django.contrib import admin
from .models import District, Division, Union, Upazila, UserLocation


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ("bn_name", "name", "division")
    search_fields = ("name", "bn_name")


@admin.register(Upazila)
class UpazilaAdmin(admin.ModelAdmin):
    list_display = ("bn_name", "name", "district")
    search_fields = ("name", "bn_name")


@admin.register(Union)
class UnionAdmin(admin.ModelAdmin):
    list_display = ("bn_name", "name", "upazila")
    search_fields = ("name", "bn_name")


admin.site.register(Division)
admin.site.register(UserLocation)