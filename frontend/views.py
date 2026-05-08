from django.shortcuts import render

def home(request):
    return render(request, 'index.html')

def login_page(request):
    return render(request, 'login.html')

def dashboard(request):
    return render(request, 'dashboard.html')

def booking_page(request):
    return render(request, 'booking.html')

def management_page(request):
    return render(request, 'management.html')