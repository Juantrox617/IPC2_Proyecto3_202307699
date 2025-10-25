from django.urls import path
from core import views

urlpatterns = [
    path('', views.index, name='index'),
    path('cargar-configuracion/', views.cargar_configuracion, name='cargar_configuracion'),
    path('cargar-consumo/', views.cargar_consumo, name='cargar_consumo'),
    path('consultar-datos/', views.consultar_datos, name='consultar_datos'),
    path('crear-datos/', views.crear_datos, name='crear_datos'),
    path('generar-factura/', views.generar_factura, name='generar_factura'),
    path('generar-factura-pdf/', views.generar_factura_pdf, name='generar_factura_pdf'),
    path('reportes-pdf/', views.reportes_pdf, name='reportes_pdf'),
    path('analisis-ventas/', views.analisis_ventas, name='analisis_ventas'),
    path('reset/', views.reset_database, name='reset_database'),
    path('ayuda/', views.ayuda, name='ayuda'),
]
