from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    # 🏠 หน้าแรก
    path('', views.home, name='home'),

    # 🔐 Auth
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', LogoutView.as_view(next_page='home'), name='logout'),

    # 🛠️ หลังบ้าน (Admin)
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-menu/', views.add_menu, name='add_menu'),
    path('edit-menu/<int:id>/', views.edit_menu, name='edit_menu'),
    path('delete-menu/<int:id>/', views.delete_menu, name='delete_menu'),

    # 🛒 ตะกร้า
    path('add-to-cart/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('update-cart/<int:item_id>/<str:action>/', views.update_cart, name='update_cart'),
    path('remove-from-cart/<int:id>/', views.remove_from_cart, name='remove_from_cart'),

    # 💳 Checkout / ชำระเงิน
    path('checkout/', views.checkout, name='checkout'),
    path('my-orders/', views.my_orders, name='my_orders'),

    # 📦 จัดการออเดอร์ (แอดมิน)
    path('orders/', views.order_list, name='order_list'),
    path('orders/delete/<int:id>/', views.delete_order, name='delete_order'),
]