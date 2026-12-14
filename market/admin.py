from django.contrib import admin
from .models import Category, Species, Preference, Listing, Saved, Inquiry

admin.site.site_header = "ROSTOK · Управление"


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ("title", "seller", "city", "price", "active")
    list_filter = ("active", "stage", "species__category")
    search_fields = ("title", "city", "seller__username")
    list_editable = ("active",)


@admin.register(Species)
class SpeciesAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "level", "pet_ok")
    search_fields = ("name", "category__name")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")


@admin.register(Preference)
class PreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "budget", "pets")
    search_fields = ("user__username",)


@admin.register(Saved)
class SavedAdmin(admin.ModelAdmin):
    list_display = ("user", "listing", "kind")
    search_fields = ("user__username", "listing__title")


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ("buyer", "listing", "created")
    search_fields = ("buyer__username", "listing__title")
