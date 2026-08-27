from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from rutinas.models import RoutineAssignment
from usuarios.decorators import staff_required
from usuarios.face import analyze_image, identify_user
from usuarios.forms import ProfileForm, RegisterForm
from usuarios.models import (
    Attendance,
    CheckInMethod,
    FaceImage,
    Membership,
    Payment,
    PaymentStatus,
    Profile,
)


def landing(request):
    if request.user.is_authenticated:
        return redirect("inicio")
    return render(request, "landing.html")


def register(request):
    if request.user.is_authenticated:
        return redirect("inicio")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Cuenta creada. Completa tu perfil y registra tu rostro.")
        return redirect("perfil")
    return render(request, "registration/register.html", {"form": form})


@login_required
def inicio(request):
    if request.user.is_staff:
        return redirect("panel")
    profile = request.user.profile
    membership = profile.active_membership
    routines = (
        RoutineAssignment.objects.filter(user=request.user)
        .select_related("routine")
        .prefetch_related("routine__exercises")
    )
    payments = request.user.payments.all()[:6]
    attendances = request.user.attendances.all()[:6]
    return render(
        request,
        "usuarios/inicio.html",
        {
            "profile": profile,
            "membership": membership,
            "routines": routines,
            "payments": payments,
            "attendances": attendances,
        },
    )


@login_required
def perfil(request):
    profile = request.user.profile
    form = ProfileForm(request.POST or None, instance=profile, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Perfil actualizado.")
        return redirect("perfil")
    return render(
        request,
        "usuarios/perfil.html",
        {
            "form": form,
            "profile": profile,
            "membership": profile.active_membership,
            "face_images": request.user.face_images.all()[:6],
        },
    )


@login_required
def historial_pagos(request):
    return render(
        request,
        "usuarios/pagos.html",
        {"payments": request.user.payments.select_related("membership")},
    )


@login_required
def historial_asistencia(request):
    return render(
        request,
        "usuarios/asistencia.html",
        {"attendances": request.user.attendances.all()},
    )


@login_required
def enrolar_rostro(request):
    return render(request, "usuarios/enrolar.html")


@login_required
@require_POST
def enrolar_rostro_guardar(request):
    image = request.FILES.get("image")
    if not image:
        return JsonResponse({"ok": False, "error": "No se recibió imagen."}, status=400)

    raw = image.read()
    scan = analyze_image(raw)
    if not scan.face_found:
        return JsonResponse(
            {"ok": False, "error": "No se detectó un rostro. Acércate a la cámara e inténtalo de nuevo."},
            status=400,
        )

    image.seek(0)
    FaceImage.objects.create(user=request.user, image=image, image_hash=scan.image_hash)
    if scan.encoding:
        profile = request.user.profile
        profile.face_encoding = scan.encoding
        profile.save(update_fields=["face_encoding"])

    return JsonResponse(
        {
            "ok": True,
            "hash": scan.image_hash,
            "backend": scan.backend,
            "message": "Rostro registrado. Ya puedes entrar por kiosco.",
        }
    )


@ensure_csrf_cookie
def kiosco(request):
    return render(request, "usuarios/kiosco.html")


@require_POST
def kiosco_reconocer(request):
    image = request.FILES.get("image")
    if not image:
        return JsonResponse({"ok": False, "error": "No se recibió imagen."}, status=400)

    user, scan = identify_user(image.read())
    if not user:
        error = "No se detectó un rostro." if not scan.face_found else "Rostro no registrado."
        return JsonResponse({"ok": False, "error": error, "backend": scan.backend}, status=404)

    last = user.attendances.order_by("-check_in").first()
    if not last or (timezone.now() - last.check_in).total_seconds() > 600:
        Attendance.objects.create(user=user, method=CheckInMethod.FACIAL)
    login(request, user)
    membership = user.profile.active_membership
    return JsonResponse(
        {
            "ok": True,
            "backend": scan.backend,
            "hash": scan.image_hash,
            "redirect": "/inicio/",
            "user": {
                "name": user.get_full_name() or user.username,
                "username": user.username,
                "membership": membership.get_plan_display() if membership else "Sin membresía",
                "active": bool(membership and membership.is_active),
            },
        }
    )


@staff_required
def panel(request):
    today = timezone.localdate()
    users_count = Profile.objects.count()
    active_memberships = Membership.objects.filter(end_date__gte=today).count()
    pending_payments = Payment.objects.filter(status=PaymentStatus.PENDIENTE)
    attended_today = (
        Attendance.objects.filter(check_in__date=today).values("user").distinct().count()
    )
    recent_users = Profile.objects.select_related("user").order_by("-user__date_joined")[:8]
    today_attendance = Attendance.objects.filter(check_in__date=today).select_related("user")
    return render(
        request,
        "panel/dashboard.html",
        {
            "users_count": users_count,
            "active_memberships": active_memberships,
            "pending_count": pending_payments.count(),
            "pending_payments": pending_payments.select_related("user")[:8],
            "attended_today": attended_today,
            "recent_users": recent_users,
            "today_attendance": today_attendance,
        },
    )


@staff_required
def panel_usuarios(request):
    q = request.GET.get("q", "").strip()
    profiles = Profile.objects.select_related("user").order_by("user__first_name")
    if q:
        profiles = profiles.filter(
            Q(user__username__icontains=q)
            | Q(user__first_name__icontains=q)
            | Q(user__last_name__icontains=q)
            | Q(user__email__icontains=q)
        )
    return render(request, "panel/usuarios.html", {"profiles": profiles, "q": q})


@staff_required
def panel_usuario_detalle(request, user_id):
    from django.contrib.auth.models import User

    from usuarios.forms import AssignmentForm, MembershipForm, PaymentForm

    member = get_object_or_404(User, pk=user_id)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "membership":
            form = MembershipForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Membresía guardada.")
                return redirect("panel_usuario", user_id=member.pk)
        elif action == "payment":
            form = PaymentForm(request.POST)
            if form.is_valid():
                payment = form.save(commit=False)
                if payment.status == PaymentStatus.PAGADO:
                    payment.paid_at = timezone.now()
                payment.save()
                messages.success(request, "Pago registrado.")
                return redirect("panel_usuario", user_id=member.pk)
        elif action == "attendance":
            Attendance.objects.create(user=member, method=CheckInMethod.MANUAL)
            messages.success(request, "Asistencia registrada.")
            return redirect("panel_usuario", user_id=member.pk)
        elif action == "assign":
            form = AssignmentForm(request.POST)
            if form.is_valid():
                assignment = form.save(commit=False)
                assignment.assigned_by = request.user
                assignment.save()
                messages.success(request, "Rutina asignada.")
                return redirect("panel_usuario", user_id=member.pk)

    membership_form = MembershipForm(initial={"user": member})
    payment_form = PaymentForm(initial={"user": member})
    assignment_form = AssignmentForm(initial={"user": member})
    return render(
        request,
        "panel/usuario_detalle.html",
        {
            "member": member,
            "profile": member.profile,
            "membership": member.profile.active_membership,
            "memberships": member.memberships.all(),
            "payments": member.payments.all(),
            "attendances": member.attendances.all()[:15],
            "assignments": member.routine_assignments.select_related("routine"),
            "membership_form": membership_form,
            "payment_form": payment_form,
            "assignment_form": assignment_form,
        },
    )


@staff_required
def panel_pagos(request):
    payments = Payment.objects.select_related("user", "membership")
    if request.method == "POST":
        payment = get_object_or_404(Payment, pk=request.POST.get("payment_id"))
        payment.status = PaymentStatus.PAGADO
        payment.paid_at = timezone.now()
        payment.save(update_fields=["status", "paid_at"])
        messages.success(request, f"Pago de {payment.user} marcado como pagado.")
        return redirect("panel_pagos")
    return render(request, "panel/pagos.html", {"payments": payments})


@staff_required
def panel_asistencia(request):
    today = timezone.localdate()
    attendances = Attendance.objects.select_related("user")
    return render(
        request,
        "panel/asistencia.html",
        {"attendances": attendances, "today": today},
    )
