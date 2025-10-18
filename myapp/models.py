from django.db import models


from .base_models import BaseModel 

class Client(BaseModel):
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    
    def __str__(self):
        return self.name

class Product(BaseModel): 
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)
    # ADICIONE o campo image para Ponto 5 (Mídia)
    image = models.ImageField(upload_to='products/', blank=True, null=True) 

    def __str__(self):
        return self.name
    
STATUS_CHOICES = (
    ('pending', 'Pendente'),
    ('delivered', 'Entregue'),
    ('cancelled', 'Cancelado'),
)

class Order(BaseModel):
    customer_name = models.CharField(max_length=150)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    products = models.ManyToManyField(Product, through='OrderItem', related_name='orders')

    def __str__(self):
        return f"Pedido #{self.pk} - {self.customer_name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price_at_order = models.DecimalField(max_digits=10, decimal_places=2) 

    class Meta:
        unique_together = ('order', 'product') 

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"    