from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from rutinas.models import Routine, RoutineAssignment
from usuarios.decorators import staff_required
from usuarios.forms import ExerciseFormSet, RoutineForm
from usuarios.models import Profile


@login_required
def mis_rutinas(request):
    assignments = (
        RoutineAssignment.objects.filter(user=request.user)
        .select_related("routine")
        .prefetch_related("routine__exercises")
    )
    return render(request, "rutinas/mis_rutinas.html", {"assignments": assignments})


@staff_required
def rutina_lista(request):
    routines = Routine.objects.prefetch_related("exercises", "assignments")
    return render(request, "rutinas/lista.html", {"routines": routines})


@staff_required
def rutina_crear(request):
    form = RoutineForm(request.POST or None)
    formset = ExerciseFormSet(request.POST or None)
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        routine = form.save(commit=False)
        routine.created_by = request.user
        routine.save()
        formset.instance = routine
        formset.save()
        messages.success(request, "Rutina creada.")
        return redirect("rutina_lista")
    return render(request, "rutinas/form.html", {"form": form, "formset": formset, "title": "Nueva rutina"})


@staff_required
def rutina_editar(request, pk):
    routine = get_object_or_404(Routine, pk=pk)
    form = RoutineForm(request.POST or None, instance=routine)
    formset = ExerciseFormSet(request.POST or None, instance=routine)
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        form.save()
        formset.save()
        messages.success(request, "Rutina actualizada.")
        return redirect("rutina_lista")
    return render(
        request,
        "rutinas/form.html",
        {"form": form, "formset": formset, "title": f"Editar {routine.name}"},
    )


@staff_required
def rutina_eliminar(request, pk):
    routine = get_object_or_404(Routine, pk=pk)
    if request.method == "POST":
        routine.delete()
        messages.success(request, "Rutina eliminada.")
        return redirect("rutina_lista")
    return render(request, "rutinas/confirmar_eliminar.html", {"routine": routine})


@staff_required
@require_POST
def rutina_asignar_nivel(request, pk):
    routine = get_object_or_404(Routine, pk=pk)
    profiles = Profile.objects.filter(experience_level=routine.experience_level).select_related("user")
    created = 0
    for profile in profiles:
        _, was_created = RoutineAssignment.objects.get_or_create(
            user=profile.user,
            routine=routine,
            defaults={"assigned_by": request.user},
        )
        if was_created:
            created += 1
    messages.success(
        request,
        f"Rutina asignada a {created} usuario(s) de nivel {routine.get_experience_level_display()}.",
    )
    return redirect("rutina_lista")
