from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import login
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from .models import MenuItem, Category, Order, OrderItem


def staff_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_staff:
            return HttpResponseForbidden('ไม่มีสิทธิ์เข้าใช้งาน')
        return view_func(request, *args, **kwargs)
    return wrapper


# ✅ HOME + SEARCH (มี 2 เงื่อนไขแล้ว)
def home(request):
    items = MenuItem.objects.filter(is_available=True)
    categories = Category.objects.all()

    search = request.GET.get('search')
    category_id = request.GET.get('category')

    if search:
        items = items.filter(name__icontains=search)

    if category_id:
        items = items.filter(category_id=category_id)

    context = {
        'items': items,
        'categories': categories,
    }
    return render(request, 'menu/home.html', context)


def signup_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('dashboard')
        return redirect('home')

    form = UserCreationForm(request.POST or None)

    for field in form.fields.values():
        field.widget.attrs.update({'class': 'form-control'})

    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.is_staff = False
        user.save()

        login(request, user)
        return redirect('home')

    return render(request, 'menu/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('dashboard')
        return redirect('home')

    form = AuthenticationForm(request, data=request.POST or None)

    for field in form.fields.values():
        field.widget.attrs.update({'class': 'form-control'})

    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)

        if user.is_staff:
            return redirect('dashboard')
        return redirect('home')

    return render(request, 'menu/login.html', {'form': form})


@staff_required
def dashboard(request):
    items = MenuItem.objects.all().order_by('-id')
    return render(request, 'menu/dashboard.html', {'items': items})


@staff_required
def add_menu(request):
    categories = Category.objects.all().order_by('name')

    if request.method == 'POST':
        category_id = request.POST.get('category')

        MenuItem.objects.create(
            category=get_object_or_404(Category, id=category_id),
            name=request.POST.get('name', '').strip(),
            price=request.POST.get('price'),
            image=request.FILES.get('image'),
            image_url=request.POST.get('image_url', '').strip(),
            is_available=request.POST.get('is_available') == 'on'
        )
        return redirect('dashboard')

    return render(request, 'menu/add_menu.html', {'categories': categories})


@staff_required
def edit_menu(request, id):
    item = get_object_or_404(MenuItem, id=id)
    categories = Category.objects.all().order_by('name')

    if request.method == 'POST':
        category_id = request.POST.get('category')

        item.category = get_object_or_404(Category, id=category_id)
        item.name = request.POST.get('name', '').strip()
        item.price = request.POST.get('price')

        if request.FILES.get('image'):
            item.image = request.FILES.get('image')

        item.image_url = request.POST.get('image_url', '').strip()
        item.is_available = request.POST.get('is_available') == 'on'
        item.save()

        return redirect('dashboard')

    return render(request, 'menu/edit_menu.html', {
        'item': item,
        'categories': categories
    })


@staff_required
def delete_menu(request, id):
    item = get_object_or_404(MenuItem, id=id)
    item.delete()
    return redirect('dashboard')


@login_required
def add_to_cart(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id)

    cart = request.session.get('cart', {})
    item_id_str = str(item_id)

    if item_id_str in cart:
        cart[item_id_str]['quantity'] += 1
    else:
        cart[item_id_str] = {
            'name': item.name,
            'price': float(item.price),
            'quantity': 1,
            'image': item.image.url if item.image else '',
            'image_url': item.image_url if item.image_url else '',
            'category': item.category.name if item.category else ''
        }

    request.session['cart'] = cart
    request.session.modified = True
    return redirect('cart')


@login_required
def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for item_id, data in cart.items():
        quantity = data.get('quantity', 1)
        price = data.get('price', 0)
        subtotal = price * quantity
        total += subtotal

        cart_items.append({
            'id': item_id,
            'name': data.get('name', ''),
            'price': price,
            'quantity': quantity,
            'image': data.get('image', ''),
            'image_url': data.get('image_url', ''),
            'category': data.get('category', ''),
            'subtotal': subtotal,
        })

    return render(request, 'menu/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


@login_required
def update_cart(request, item_id, action):
    cart = request.session.get('cart', {})
    item_id_str = str(item_id)

    if item_id_str in cart:
        if action == 'increase':
            cart[item_id_str]['quantity'] += 1
        elif action == 'decrease':
            cart[item_id_str]['quantity'] -= 1

            if cart[item_id_str]['quantity'] <= 0:
                del cart[item_id_str]

    request.session['cart'] = cart
    request.session.modified = True
    return redirect('cart')


@login_required
def remove_from_cart(request, id):
    cart = request.session.get('cart', {})
    item_id_str = str(id)

    if item_id_str in cart:
        del cart[item_id_str]

    request.session['cart'] = cart
    request.session.modified = True
    return redirect('cart')


@login_required
def checkout(request):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('cart')

    cart_items = []
    total = 0

    for item_id, data in cart.items():
        quantity = data.get('quantity', 1)
        price = data.get('price', 0)
        subtotal = price * quantity
        total += subtotal

        cart_items.append({
            'id': item_id,
            'name': data.get('name', ''),
            'price': price,
            'quantity': quantity,
            'image': data.get('image', ''),
            'image_url': data.get('image_url', ''),
            'category': data.get('category', ''),
            'subtotal': subtotal,
        })

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        payment_method = request.POST.get('payment_method', 'cash')
        slip_image = request.FILES.get('slip_image')

        if not full_name or not phone or not address:
            return render(request, 'menu/checkout.html', {
                'cart_items': cart_items,
                'total': total,
                'error': 'กรุณากรอกข้อมูลให้ครบ'
            })

        if payment_method == 'transfer' and not slip_image:
            return render(request, 'menu/checkout.html', {
                'cart_items': cart_items,
                'total': total,
                'error': 'กรุณาแนบสลิปการโอนเงิน'
            })

        order = Order.objects.create(
            customer=request.user,
            full_name=full_name,
            phone=phone,
            address=address,
            payment_method=payment_method,
            payment_status=(payment_method == 'transfer'),
            slip_image=slip_image,
            status='pending'
        )

        for item_id, data in cart.items():
            item = get_object_or_404(MenuItem, id=item_id)

            OrderItem.objects.create(
                order=order,
                menu_item=item,
                quantity=data.get('quantity', 1),
                price=item.price
            )

        request.session['cart'] = {}
        request.session.modified = True

        return render(request, 'menu/checkout_success.html', {'order': order})

    return render(request, 'menu/checkout.html', {
        'cart_items': cart_items,
        'total': total
    })


@login_required
def my_orders(request):
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'menu/my_orders.html', {'orders': orders})


@staff_required
def order_list(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'menu/order_list.html', {'orders': orders})


@staff_required
def delete_order(request, id):
    order = get_object_or_404(Order, id=id)
    order.delete()
    return redirect('order_list')