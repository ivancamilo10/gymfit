from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from rutinas.models import Exercise, Routine, RoutineAssignment
from usuarios.models import (
    Attendance,
    CheckInMethod,
    ExperienceLevel,
    Membership,
    MembershipPlan,
    Payment,
    PaymentStatus,
    Profile,
)


class Command(BaseCommand):
    help = "Crea usuarios, rutinas, pagos y asistencias de demostración."

    def handle(self, *args, **options):
        password = "GymFit#2026"
        today = timezone.localdate()

        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "first_name": "Lina",
                "last_name": "Admin",
                "email": "admin@gymfit.local",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        admin.set_password(password)
        admin.is_staff = True
        admin.is_superuser = True
        admin.save()

        members = [
            ("ana", "Ana", "Ruiz", "ana@gymfit.local", ExperienceLevel.PRINCIPIANTE, MembershipPlan.MENSUAL, 499),
            ("carlos", "Carlos", "Mena", "carlos@gymfit.local", ExperienceLevel.INTERMEDIO, MembershipPlan.TRIMESTRAL, 1299),
            ("sofia", "Sofía", "Vega", "sofia@gymfit.local", ExperienceLevel.AVANZADO, MembershipPlan.ANUAL, 3999),
        ]
        users = {}
        for username, first, last, email, level, plan, price in members:
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={"first_name": first, "last_name": last, "email": email},
            )
            user.first_name = first
            user.last_name = last
            user.email = email
            user.set_password(password)
            user.save()
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.phone = "555-0100"
            profile.experience_level = level
            profile.save()
            users[username] = user
            end = today + timedelta(days=30 if plan == MembershipPlan.MENSUAL else 90 if plan == MembershipPlan.TRIMESTRAL else 365)
            membership, _ = Membership.objects.get_or_create(
                user=user,
                plan=plan,
                start_date=today - timedelta(days=5),
                defaults={"end_date": end, "price": price},
            )
            Payment.objects.get_or_create(
                user=user,
                membership=membership,
                description=f"Membresía {membership.get_plan_display()}",
                defaults={
                    "amount": price,
                    "status": PaymentStatus.PAGADO if username != "sofia" else PaymentStatus.PENDIENTE,
                    "paid_at": timezone.now() if username != "sofia" else None,
                },
            )

        Payment.objects.get_or_create(
            user=users["carlos"],
            description="Suplemento / lockers",
            defaults={"amount": 250, "status": PaymentStatus.PENDIENTE},
        )

        Attendance.objects.get_or_create(
            user=users["ana"],
            method=CheckInMethod.MANUAL,
            check_in=timezone.now().replace(hour=7, minute=15, second=0, microsecond=0),
        )
        Attendance.objects.get_or_create(
            user=users["carlos"],
            method=CheckInMethod.FACIAL,
            check_in=timezone.now().replace(hour=8, minute=2, second=0, microsecond=0),
        )

        routines_data = [
            (
                "Fundamentos de fuerza",
                ExperienceLevel.PRINCIPIANTE,
                40,
                "Técnica y control para quien empieza.",
                [
                    ("Sentadilla goblet", 3, "10", 75, 1),
                    ("Press de pecho en máquina", 3, "10", 60, 2),
                    ("Remo con mancuerna", 3, "10", 60, 3),
                    ("Plancha", 3, "30s", 45, 4),
                ],
            ),
            (
                "Hipertrofia torso",
                ExperienceLevel.INTERMEDIO,
                55,
                "Volumen para pecho, espalda y hombros.",
                [
                    ("Press banca", 4, "8-10", 90, 1),
                    ("Dominadas asistidas", 4, "8", 90, 2),
                    ("Press militar", 3, "10", 75, 3),
                    ("Face pull", 3, "15", 45, 4),
                ],
            ),
            (
                "Potencia y acondicionamiento",
                ExperienceLevel.AVANZADO,
                50,
                "Cargas altas y densidad.",
                [
                    ("Peso muerto", 5, "5", 120, 1),
                    ("Front squat", 4, "6", 110, 2),
                    ("Push press", 4, "6", 90, 3),
                    ("Sprint en bicicleta", 6, "20s", 40, 4),
                ],
            ),
        ]

        for name, level, duration, desc, exercises in routines_data:
            routine, _ = Routine.objects.get_or_create(
                name=name,
                defaults={
                    "experience_level": level,
                    "duration_minutes": duration,
                    "description": desc,
                    "created_by": admin,
                },
            )
            if not routine.exercises.exists():
                Exercise.objects.bulk_create(
                    [
                        Exercise(
                            routine=routine,
                            name=ex[0],
                            sets=ex[1],
                            reps=ex[2],
                            rest_seconds=ex[3],
                            order=ex[4],
                        )
                        for ex in exercises
                    ]
                )
            for user in users.values():
                if user.profile.experience_level == level:
                    RoutineAssignment.objects.get_or_create(
                        user=user, routine=routine, defaults={"assigned_by": admin}
                    )

        self.stdout.write(self.style.SUCCESS(f"Datos demo listos. Contraseña de todos: {password}"))
        self.stdout.write("Admin: admin | Socios: ana, carlos, sofia")
