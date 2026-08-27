from django.urls import path

from . import views

urlpatterns = [
    path("", views.landing, name="landing"),
    path("registro/", views.register, name="registro"),
    path("inicio/", views.inicio, name="inicio"),
    path("perfil/", views.perfil, name="perfil"),
    path("pagos/", views.historial_pagos, name="pagos"),
    path("asistencia/", views.historial_asistencia, name="asistencia"),
    path("rostro/", views.enrolar_rostro, name="enrolar_rostro"),
    path("rostro/guardar/", views.enrolar_rostro_guardar, name="enrolar_rostro_guardar"),
    path("kiosco/", views.kiosco, name="kiosco"),
    path("kiosco/reconocer/", views.kiosco_reconocer, name="kiosco_reconocer"),
    path("panel/", views.panel, name="panel"),
    path("panel/usuarios/", views.panel_usuarios, name="panel_usuarios"),
    path("panel/usuarios/<int:user_id>/", views.panel_usuario_detalle, name="panel_usuario"),
    path("panel/pagos/", views.panel_pagos, name="panel_pagos"),
    path("panel/asistencia/", views.panel_asistencia, name="panel_asistencia"),
]
