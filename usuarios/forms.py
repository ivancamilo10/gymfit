from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from rutinas.models import Exercise, Routine, RoutineAssignment
from usuarios.models import (
    ExperienceLevel,
    Membership,
    Payment,
    Profile,
)


class StyledFormMixin:
    def _style(self):
        for field in self.fields.values():
            css = "field-input"
            if isinstance(field.widget, forms.CheckboxInput):
                css = "field-check"
            elif isinstance(field.widget, forms.Textarea):
                css = "field-input field-textarea"
                field.widget.attrs.setdefault("rows", 3)
            field.widget.attrs["class"] = css

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()


class RegisterForm(StyledFormMixin, UserCreationForm):
    first_name = forms.CharField(label="Nombre", max_length=150)
    last_name = forms.CharField(label="Apellido", max_length=150)
    email = forms.EmailField(label="Correo")
    phone = forms.CharField(label="Teléfono", max_length=20, required=False)
    birth_date = forms.DateField(
        label="Fecha de nacimiento",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    experience_level = forms.ChoiceField(
        label="Nivel de experiencia", choices=ExperienceLevel.choices
    )

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "birth_date",
            "experience_level",
            "password1",
            "password2",
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.phone = self.cleaned_data.get("phone", "")
            profile.birth_date = self.cleaned_data.get("birth_date")
            profile.experience_level = self.cleaned_data["experience_level"]
            profile.save()
        return user


class ProfileForm(StyledFormMixin, forms.ModelForm):
    first_name = forms.CharField(label="Nombre", max_length=150)
    last_name = forms.CharField(label="Apellido", max_length=150)
    email = forms.EmailField(label="Correo")

    class Meta:
        model = Profile
        fields = ("phone", "birth_date", "experience_level")
        widgets = {"birth_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user")
        super().__init__(*args, **kwargs)
        self.fields["first_name"].initial = self.user.first_name
        self.fields["last_name"].initial = self.user.last_name
        self.fields["email"].initial = self.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        self.user.first_name = self.cleaned_data["first_name"]
        self.user.last_name = self.cleaned_data["last_name"]
        self.user.email = self.cleaned_data["email"]
        if commit:
            self.user.save()
            profile.save()
        return profile


class MembershipForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Membership
        fields = ("user", "plan", "start_date", "end_date", "price")
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }


class PaymentForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Payment
        fields = ("user", "membership", "amount", "description", "status")


class AttendanceForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ("user", "method")


class RoutineForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Routine
        fields = ("name", "description", "experience_level", "duration_minutes")


class ExerciseForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Exercise
        fields = ("name", "sets", "reps", "rest_seconds", "order")


class AssignmentForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = RoutineAssignment
        fields = ("user", "routine", "notes")


ExerciseFormSet = forms.inlineformset_factory(
    Routine,
    Exercise,
    form=ExerciseForm,
    extra=4,
    can_delete=True,
)
