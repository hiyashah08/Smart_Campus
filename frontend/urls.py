from django.urls import path
from .views import home, login_page, dashboard, booking_page, management_page

urlpatterns = [
    path('', home),
    path('login/', login_page),
    path('dashboard/', dashboard),
    path('booking/', booking_page),
    path('management/', management_page),
]