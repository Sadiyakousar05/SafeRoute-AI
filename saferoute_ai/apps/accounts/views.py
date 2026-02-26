import random
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, UserLoginForm
from .models import User
from django.conf import settings
# from twilio.rest import Client

def send_otp(phone_number, otp):
    # Twilio integration placeholder
    try:
        # client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        # message = client.messages.create(
        #     body=f"Your SafeRoute AI verification code is: {otp}",
        #     from_=settings.TWILIO_PHONE_NUMBER,
        #     to=phone_number
        # )
        print(f"OTP {otp} sent to {phone_number}") # For debugging
        return True
    except Exception as e:
        print(f"Error sending OTP: {e}")
        return False

def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            messages.success(request, "Registration successful! Welcome to SafeRoute AI.")
            return redirect('dashboard:home')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard:home')
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = UserLoginForm()
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('accounts:login')

def verify_otp_view(request):
    return redirect('dashboard:home')

@login_required
def profile_view(request):
    if request.method == 'POST':
        if 'profile_picture' in request.FILES:
            request.user.profile_picture = request.FILES['profile_picture']
        request.user.emergency_contact_name = request.POST.get('emergency_name')
        request.user.emergency_contact_phone = request.POST.get('emergency_phone')
        request.user.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'user': request.user})
