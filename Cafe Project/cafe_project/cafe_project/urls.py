from django.contrib import admin
from django.urls import path, include

# 👇 เพิ่ม 2 ตัวนี้ (สำหรับ media)
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),

    # 👇 เชื่อมกับ app menu
    path('', include('menu.urls')),
]


# 👇 สำคัญ (ให้รูปแสดงได้ตอน dev)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)