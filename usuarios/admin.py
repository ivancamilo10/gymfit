from django.contrib import admin

from .models import Attendance, FaceImage, Membership, Payment, Profile


class MembershipInline(admin.TabularInline):
    model = Membership
    extra = 0


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "experience_level")
    search_fields = ("user__username", "user__first_name", "user__last_name")
    inlines = [MembershipInline, PaymentInline]


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "plan", "start_date", "end_date", "price")
    list_filter = ("plan",)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("user", "amount", "status", "created_at")
    list_filter = ("status",)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("user", "check_in", "method")
    list_filter = ("method",)


@admin.register(FaceImage)
class FaceImageAdmin(admin.ModelAdmin):
    list_display = ("user", "image_hash", "created_at")
    readonly_fields = ("image_hash",)
