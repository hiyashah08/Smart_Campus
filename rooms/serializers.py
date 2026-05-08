from rest_framework import serializers
from .models import Room, Booking, FailedBooking


from django.utils import timezone
from django.db.models import Q
import datetime

class RoomSerializer(serializers.ModelSerializer):
    status_label = serializers.SerializerMethodField()
    has_active_or_future_bookings = serializers.SerializerMethodField()

    class Meta:
        model = Room
        fields = '__all__'

    def get_has_active_or_future_bookings(self, obj):
        now = timezone.localtime(timezone.now())
        today = now.date()
        current_time = now.time()
        return Booking.objects.filter(room=obj).filter(
            Q(date__gt=today) | Q(date=today, end_time__gt=current_time)
        ).exists()

    def get_status_label(self, obj):
        if not obj.is_available:
            return "Maintenance"
            
        now = timezone.localtime(timezone.now())
        today = now.date()
        current_time = now.time()
        
        # Check if currently occupied
        is_occupied = Booking.objects.filter(
            room=obj,
            date=today,
            start_time__lte=current_time,
            end_time__gt=current_time
        ).exists()
        
        if is_occupied:
            return "Occupied Now"
            
        # Check if booked in the future
        has_future = Booking.objects.filter(room=obj).filter(
            Q(date__gt=today) | Q(date=today, start_time__gt=current_time)
        ).exists()
        
        if has_future:
            return "Booked (Future)"
            
        return "Available"


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = ['user']

    def validate(self, data):
        if data['start_time'] >= data['end_time']:
            raise serializers.ValidationError({"end_time": "End time must be after start time."})
        return data


class FailedBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = FailedBooking
        fields = '__all__'