from django.conf import settings
from django.db import models
from django.utils import timezone


class ExperienceLevel(models.TextChoices):
    PRINCIPIANTE = "principiante", "Principiante"
    INTERMEDIO = "intermedio", "Intermedio"
    AVANZADO = "avanzado", "Avanzado"


class MembershipPlan(models.TextChoices):
    MENSUAL = "mensual", "Mensual"
    TRIMESTRAL = "trimestral", "Trimestral"
    ANUAL = "anual", "Anual"


class PaymentStatus(models.TextChoices):
    PENDIENTE = "pendiente", "Pendiente"
    PAGADO = "pagado", "Pagado"


class CheckInMethod(models.TextChoices):
    MANUAL = "manual", "Manual"
    FACIAL = "facial", "Reconocimiento facial"


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    phone = models.CharField("teléfono", max_length=20, blank=True)
    birth_date = models.DateField("fecha de nacimiento", null=True, blank=True)
    experience_level = models.CharField(
        "nivel",
        max_length=20,
        choices=ExperienceLevel.choices,
        default=ExperienceLevel.PRINCIPIANTE,
    )
    face_encoding = models.JSONField("encoding facial", null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "perfil"
        verbose_name_plural = "perfiles"

    def __str__(self):
        return self.user.get_full_name() or self.user.username

    @property
    def active_membership(self):
        today = timezone.localdate()
        return (
            self.user.memberships.filter(end_date__gte=today)
            .order_by("-end_date")
            .first()
        )


class Membership(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships"
    )
    plan = models.CharField(max_length=20, choices=MembershipPlan.choices)
    start_date = models.DateField()
    end_date = models.DateField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-end_date"]
        verbose_name = "membresía"
        verbose_name_plural = "membresías"

    def __str__(self):
        return f"{self.user} · {self.get_plan_display()}"

    @property
    def is_active(self):
        return self.end_date >= timezone.localdate()


class Payment(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="payments"
    )
    membership = models.ForeignKey(
        Membership, on_delete=models.SET_NULL, null=True, blank=True, related_name="payments"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=200)
    status = models.CharField(
        max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDIENTE
    )
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "pago"
        verbose_name_plural = "pagos"

    def __str__(self):
        return f"{self.user} · {self.amount} · {self.status}"


class Attendance(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attendances"
    )
    check_in = models.DateTimeField(default=timezone.now)
    method = models.CharField(
        max_length=20, choices=CheckInMethod.choices, default=CheckInMethod.MANUAL
    )

    class Meta:
        ordering = ["-check_in"]
        verbose_name = "asistencia"
        verbose_name_plural = "asistencias"

    def __str__(self):
        return f"{self.user} · {self.check_in:%Y-%m-%d %H:%M}"


class FaceImage(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="face_images"
    )
    image = models.ImageField(upload_to="faces/%Y/%m/")
    image_hash = models.CharField(max_length=64, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "foto facial"
        verbose_name_plural = "fotos faciales"

    def __str__(self):
        return f"{self.user} · {self.image_hash[:10]}"
