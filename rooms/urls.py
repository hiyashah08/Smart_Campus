from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RoomViewSet, BookingViewSet, FailedBookingViewSet

router = DefaultRouter()
router.register('rooms', RoomViewSet)
router.register('bookings', BookingViewSet)
router.register('failed-bookings', FailedBookingViewSet)

urlpatterns = [
    path('', include(router.urls)),
]