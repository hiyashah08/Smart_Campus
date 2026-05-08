from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Room, Booking, FailedBooking
from .serializers import RoomSerializer, BookingSerializer, FailedBookingSerializer


from django.utils import timezone
from django.db.models import Q

class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, partial=True, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        room = self.get_object()
        partial = kwargs.pop('partial', False)
        serializer = self.get_serializer(room, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        is_available = serializer.validated_data.get('is_available', room.is_available)
        
        # If trying to disable
        if not is_available and room.is_available:
            now = timezone.localtime(timezone.now())
            today = now.date()
            current_time = now.time()
            
            # Check ONLY currently active bookings
            is_occupied = Booking.objects.filter(
                room=room,
                date=today,
                start_time__lte=current_time,
                end_time__gt=current_time
            ).exists()
            
            if is_occupied:
                return Response({"error": "Cannot disable classroom because it is currently occupied."}, status=status.HTTP_400_BAD_REQUEST)

        self.perform_update(serializer)
        return Response(serializer.data)


class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Booking.objects.all()
        room_id = self.request.query_params.get('room')
        if room_id:
            queryset = queryset.filter(room_id=room_id)
        return queryset

    def create(self, request, *args, **kwargs):
        # We need to validate first before checking conflicts to ensure data is correct
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        room = serializer.validated_data.get('room')
        date = serializer.validated_data.get('date')
        start = serializer.validated_data.get('start_time')
        end = serializer.validated_data.get('end_time')

        if not room.is_available:
            return Response({
                "error": "This classroom is currently out of order or unavailable."
            }, status=status.HTTP_400_BAD_REQUEST)

        # 🔍 Check conflict
        conflicts = Booking.objects.filter(
            room=room,
            date=date,
            start_time__lt=end,
            end_time__gt=start
        )

        if conflicts.exists():
            # Log the failed booking
            FailedBooking.objects.create(
                user=request.user,
                room=room,
                date=date,
                start_time=start,
                end_time=end,
                reason="Room already booked (Conflict)"
            )

            # ❌ Conflict → Suggest another room
            available_rooms = Room.objects.exclude(
                id__in=Booking.objects.filter(
                    date=date,
                    start_time__lt=end,
                    end_time__gt=start
                ).values_list('room', flat=True)
            )

            suggestions = RoomSerializer(available_rooms, many=True).data

            return Response({
                "error": "Room already booked!",
                "suggestions": suggestions
            }, status=400)

        # Call perform_create using the validated data
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class FailedBookingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = FailedBooking.objects.all()
    serializer_class = FailedBookingSerializer
    permission_classes = [IsAuthenticated]