from django.urls import path

from . import views

urlpatterns = [
    path("mis-rutinas/", views.mis_rutinas, name="mis_rutinas"),
    path("panel/rutinas/", views.rutina_lista, name="rutina_lista"),
    path("panel/rutinas/nueva/", views.rutina_crear, name="rutina_crear"),
    path("panel/rutinas/<int:pk>/editar/", views.rutina_editar, name="rutina_editar"),
    path("panel/rutinas/<int:pk>/eliminar/", views.rutina_eliminar, name="rutina_eliminar"),
    path("panel/rutinas/<int:pk>/asignar-nivel/", views.rutina_asignar_nivel, name="rutina_asignar_nivel"),
]
