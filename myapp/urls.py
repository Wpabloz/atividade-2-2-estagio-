from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('consultas-avancadas/', views.advanced_queries_view, name='advanced_queries'),
    path('clientes/', views.clients_list, name='clients_list'),
    
    # URLs do painel administrativo
    path('painel/', views.admin_dashboard, name='admin_dashboard'),

    # URLs para Clientes
    path('painel/client/add/', views.admin_client_add, name='admin_client_add'),
    path('painel/client/<int:client_id>/edit/', views.admin_client_edit, name='admin_client_edit'),
    path('painel/client/<int:client_id>/delete/', views.admin_client_delete, name='admin_client_delete'),

    # URLs para Produtos
    path('painel/product/add/', views.admin_product_add, name='admin_product_add'),
    path('painel/product/<int:product_id>/edit/', views.admin_product_edit, name='admin_product_edit'),
    path('painel/product/<int:product_id>/delete/', views.admin_product_delete, name='admin_product_delete'),

    # URLs para Pedidos
    path('painel/order/add/', views.admin_order_add, name='admin_order_add'),
    path('painel/order/<int:order_id>/edit/', views.admin_order_edit, name='admin_order_edit'),
    path('painel/order/<int:order_id>/delete/', views.admin_order_delete, name='admin_order_delete'),
]
