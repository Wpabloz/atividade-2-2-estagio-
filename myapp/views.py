from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.views.decorators.http import require_POST
from .models import Product, Order, Client, OrderItem

def advanced_queries_view(request):
    
    # Consultas Avançadas (Requisitos: filter, gt, lt, annotate, Sum)
    
    produtos_estoque_alto = Product.objects.filter(stock__gt=10)
    
    pedidos_pequenos = Order.objects.filter(total_amount__lt=50.00)
    
    pedidos_por_status = Order.objects.values('status').annotate(total_pedidos=Count('id'))
    
    valor_total_vendas = Order.objects.aggregate(total_sum=Sum('total_amount'))
    
    produtos_deletados = Product.all_objects.filter(is_deleted=True)
    
    context = {
        'produtos_estoque_alto': produtos_estoque_alto,
        'pedidos_pequenos': pedidos_pequenos,
        'pedidos_por_status': pedidos_por_status,
        'valor_total_vendas': valor_total_vendas.get('total_sum') or 0.00,
        'produtos_deletados': produtos_deletados,
    }
    
    return render(request, 'myapp/advanced_results.html', context)

def home(request):
    return render(request, 'home.html')

def clients_list(request):
    clients = Client.objects.all()
    return render(request, 'clients.html', {'clients': clients})

def admin_dashboard(request):
    active_tab = request.GET.get('tab', 'clients')
    editing_id = request.GET.get('edit')
    
    context = {
        'active_tab': active_tab,
        'clients': Client.objects.all() if active_tab == 'clients' else None,
        'products': Product.objects.all() if active_tab == 'products' else None,
        'orders': Order.objects.all() if active_tab == 'orders' else None,
        'all_products': Product.objects.all(),  # Para o formulário de pedidos
        'form': True if active_tab in ['clients', 'products', 'orders'] else None
    }
    # Se estiver editando um cliente
    if active_tab == 'clients' and editing_id:
        try:
            context['editing_client'] = Client.objects.get(id=editing_id)
        except Client.DoesNotExist:
            messages.error(request, 'Cliente não encontrado.')
    # Se estiver editando um produto
    if active_tab == 'products' and editing_id:
        try:
            context['editing_product'] = Product.objects.get(id=editing_id)
        except Product.DoesNotExist:
            messages.error(request, 'Produto não encontrado.')
    # Se estiver editando um pedido
    if active_tab == 'orders' and editing_id:
        try:
            context['editing_order'] = Order.objects.get(id=editing_id)
        except Order.DoesNotExist:
            messages.error(request, 'Pedido não encontrado.')
    return render(request, 'admin/dashboard.html', context)

@require_POST
def admin_client_add(request):
    name = request.POST.get('name')
    email = request.POST.get('email')
    phone = request.POST.get('phone')
    
    try:
        Client.objects.create(
            name=name,
            email=email,
            phone=phone
        )
        messages.success(request, 'Cliente adicionado com sucesso!')
    except Exception as e:
        messages.error(request, f'Erro ao adicionar cliente: {str(e)}')
        
    return redirect('admin_dashboard')

def admin_client_edit(request, client_id):
    client = get_object_or_404(Client, id=client_id)
    if request.method == 'GET':
        return render(request, 'admin/edit_client.html', {'client': client})
    if request.method == 'POST':
        try:
            client.name = request.POST.get('name')
            client.email = request.POST.get('email')
            client.phone = request.POST.get('phone')
            client.save()
            messages.success(request, 'Cliente atualizado com sucesso!')
            return redirect('admin_dashboard')
        except Exception as e:
            messages.error(request, f'Erro ao atualizar cliente: {str(e)}')
            return render(request, 'admin/edit_client.html', {'client': client})

def admin_client_delete(request, client_id):
    client = get_object_or_404(Client, id=client_id)
    if request.method == 'POST':
        try:
            client.delete()
            messages.success(request, 'Cliente excluído com sucesso!')
        except Exception as e:
            messages.error(request, f'Erro ao excluir cliente: {str(e)}')
        return redirect('admin_dashboard')
    return render(request, 'admin/confirm_delete.html', {
        'type': 'cliente',
        'cancel_url': '/painel/?tab=clients'
    })

@require_POST
def admin_product_add(request):
    try:
        product = Product.objects.create(
            name=request.POST.get('name'),
            price=request.POST.get('price'),
            stock=request.POST.get('stock')
        )
        if request.FILES.get('image'):
            product.image = request.FILES['image']
            product.save()
        messages.success(request, 'Produto adicionado com sucesso!')
    except Exception as e:
        messages.error(request, f'Erro ao adicionar produto: {str(e)}')
    return redirect('admin_dashboard')

def admin_product_edit(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'GET':
        return render(request, 'admin/edit_product.html', {'product': product})
    if request.method == 'POST':
        try:
            product.name = request.POST.get('name')
            product.price = request.POST.get('price')
            product.stock = request.POST.get('stock')
            if request.FILES.get('image'):
                product.image = request.FILES['image']
            product.save()
            messages.success(request, 'Produto atualizado com sucesso!')
            return redirect('admin_dashboard')
        except Exception as e:
            messages.error(request, f'Erro ao atualizar produto: {str(e)}')
            return render(request, 'admin/edit_product.html', {'product': product})

def admin_product_delete(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        try:
            product.delete()
            messages.success(request, 'Produto excluído com sucesso!')
        except Exception as e:
            messages.error(request, f'Erro ao excluir produto: {str(e)}')
        return redirect('admin_dashboard')
    return render(request, 'admin/confirm_delete.html', {
        'type': 'produto',
        'cancel_url': '/painel/?tab=products'
    })

@require_POST
def admin_order_add(request):
    try:
        # Criar o pedido
        order = Order.objects.create(
            customer_name=request.POST.get('customer_name'),
            status=request.POST.get('status')
        )
        
        # Adicionar os itens do pedido
        product_ids = request.POST.getlist('product_ids[]')
        quantities = request.POST.getlist('quantities[]')
        
        total_amount = 0
        for product_id, quantity in zip(product_ids, quantities):
            product = Product.objects.get(id=product_id)
            quantity = int(quantity)
            
            # Criar o item do pedido
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price_at_order=product.price
            )
            
            # Atualizar o total do pedido
            total_amount += product.price * quantity
        
        # Atualizar o valor total do pedido
        order.total_amount = total_amount
        order.save()
        
        messages.success(request, 'Pedido criado com sucesso!')
    except Exception as e:
        messages.error(request, f'Erro ao criar pedido: {str(e)}')
    
    return redirect('admin_dashboard')

def admin_order_edit(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'GET':
        return redirect(f'/painel/?tab=orders&edit={order_id}')
    if request.method == 'POST':
        try:
            order.customer_name = request.POST.get('customer_name')
            order.status = request.POST.get('status')
            order.save()
            messages.success(request, 'Pedido atualizado com sucesso!')
            return redirect('/painel/?tab=orders')
        except Exception as e:
            messages.error(request, f'Erro ao atualizar pedido: {str(e)}')
            return redirect(f'/painel/?tab=orders&edit={order_id}')

def admin_order_delete(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        try:
            order.delete()
            messages.success(request, 'Pedido excluído com sucesso!')
        except Exception as e:
            messages.error(request, f'Erro ao excluir pedido: {str(e)}')
        return redirect('admin_dashboard')
    return render(request, 'admin/confirm_delete.html', {
        'type': 'pedido',
        'cancel_url': '/painel/?tab=orders'
    })
