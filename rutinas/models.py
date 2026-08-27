from django.conf import settings
from django.db import models

from usuarios.models import ExperienceLevel


class Routine(models.Model):
    name = models.CharField("nombre", max_length=120)
    description = models.TextField("descripción", blank=True)
    experience_level = models.CharField(
        "nivel", max_length=20, choices=ExperienceLevel.choices
    )
    duration_minutes = models.PositiveIntegerField("duración (min)", default=45)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_routines",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "rutina"
        verbose_name_plural = "rutinas"

    def __str__(self):
        return self.name


class Exercise(models.Model):
    routine = models.ForeignKey(Routine, on_delete=models.CASCADE, related_name="exercises")
    name = models.CharField("ejercicio", max_length=120)
    sets = models.PositiveIntegerField("series", default=3)
    reps = models.CharField("repeticiones", max_length=40, default="10")
    rest_seconds = models.PositiveIntegerField("descanso (s)", default=60)
    order = models.PositiveIntegerField("orden", default=1)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "ejercicio"
        verbose_name_plural = "ejercicios"

    def __str__(self):
        return f"{self.routine.name} · {self.name}"


class RoutineAssignment(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="routine_assignments"
    )
    routine = models.ForeignKey(
        Routine, on_delete=models.CASCADE, related_name="assignments"
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="routine_assignments_made",
    )
    assigned_at = models.DateTimeField(auto_now_add=True)
    notes = models.CharField("notas", max_length=200, blank=True)

    class Meta:
        unique_together = ("user", "routine")
        ordering = ["-assigned_at"]
        verbose_name = "asignación"
        verbose_name_plural = "asignaciones"

    def __str__(self):
        return f"{self.user} → {self.routine}"
