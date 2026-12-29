from django.contrib import admin, messages

from . import mail
from .models import (
    AgeGroup, Category, Course, DemoSlot, Edition, Highlight, Lead, Location, Session, TechRequirement)


class EditionInline(admin.StackedInline):
    model = Edition
    extra = 0
    show_change_link = True
    filter_horizontal = ['ages', 'locations', 'requirements']


class HighlightInline(admin.TabularInline):
    model = Highlight
    extra = 1


class SessionInline(admin.TabularInline):
    model = Session
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'activity', 'category', 'is_active', 'order']
    list_editable = ['is_active', 'order']
    list_filter = ['is_active', 'activity', 'category']
    prepopulated_fields = {'slug': ['title']}
    inlines = [HighlightInline, EditionInline]


@admin.register(Edition)
class EditionAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'level', 'seats', 'is_active']
    list_filter = ['is_active', 'course']
    filter_horizontal = ['ages', 'locations', 'requirements']
    inlines = [SessionInline]


@admin.register(DemoSlot)
class DemoSlotAdmin(admin.ModelAdmin):
    list_display = ['location', 'weekday', 'start_time', 'is_active']
    list_editable = ['is_active']


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ['created_at', 'kind', 'parent_first_name', 'parent_last_name', 'phone', 'child_age',
                    'course', 'notify_status', 'confirm_status', 'contacted']
    list_editable = ['contacted']
    list_filter = ['kind', 'contacted', 'notify_status', 'confirm_status', 'course', 'location']
    search_fields = ['parent_first_name', 'parent_last_name', 'email', 'phone', 'child_first_name']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at', 'notify_status', 'confirm_status', 'mail_error']
    actions = ['resend']

    @admin.action(description="Retrimite emailurile nelivrate")
    def resend(self, request, queryset):
        failed = sum(not mail.deliver(lead) for lead in queryset)
        if failed:
            self.message_user(request, f"{failed} cereri au încă emailuri nelivrate.", messages.ERROR)
        else:
            self.message_user(request, "Toate emailurile au plecat.", messages.SUCCESS)


admin.site.register([AgeGroup, Category, Location, TechRequirement])
