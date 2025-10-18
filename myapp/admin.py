from django.contrib import admin
from .models import Product, Order, OrderItem

# Classe Inline para mostrar itens do pedido dentro do formulário Order
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1 
    fields = ('product', 'quantity', 'price_at_order') 

# Registro e configuração do modelo Order
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'total_amount', 'status', 'created_at', 'is_deleted')
    list_filter = ('status', 'is_deleted')
    inlines = [OrderItemInline] 
    # Campos de auditoria e Soft Delete como somente leitura
    readonly_fields = ('created_at', 'updated_at', 'is_deleted')

# Registro e configuração do modelo Product
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'stock', 'created_at', 'is_deleted')
    list_filter = ('is_deleted',)
    # Campos de auditoria e Soft Delete como somente leitura
    readonly_fields = ('created_at', 'updated_at', 'is_deleted')
