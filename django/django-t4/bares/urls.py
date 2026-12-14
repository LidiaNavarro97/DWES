from django.urls import path
from bares import views


urlpatterns = [
    path("", views.portada, name="portada"),
    path("bares/", views.listado, name="listado"),
    path("bares/<int:pk>/", views.detalle, name="detalle"),
    path("inspector/", views.inspector, name="inspector"),
    path("bares/buscar/", views.buscar, name="buscar"),
    path("bares/<int:pk>/plato/", views.plato, name="plato"),
    path("bares/sugerir/", views.sugerir, name="sugerir"),
    path("sugerir/gracias/", views.sugerencia_enviada, name="sugerencia_enviada"),
    path("portada-antigua/", views.portada_antigua, name="portada_antigua"),
    path("barrio/", views.elegir_barrio, name="elegir_barrio"),
    path("bares/<int:pk>/favorito/", views.alternar_favorito, name="alternar_favorito"),
    path("favoritos/", views.favoritos, name="favoritos"),

]