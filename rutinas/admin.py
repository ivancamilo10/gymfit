from django.contrib import admin

from .models import Exercise, Routine, RoutineAssignment


class ExerciseInline(admin.TabularInline):
    model = Exercise
    extra = 1


@admin.register(Routine)
class RoutineAdmin(admin.ModelAdmin):
    list_display = ("name", "experience_level", "duration_minutes")
    list_filter = ("experience_level",)
    inlines = [ExerciseInline]


@admin.register(RoutineAssignment)
class RoutineAssignmentAdmin(admin.ModelAdmin):
    list_display = ("user", "routine", "assigned_at")
