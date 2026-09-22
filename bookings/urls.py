from django.urls import path
from bookings import views

urlpatterns = [
    path('', views.home_view, name='home_view'),
    path('services/', views.index_view, name='index_view'),
    path('about/', views.about_view, name='about_view'),
    path('contact/', views.contact_view, name='contact_view'),
    path('success/<int:booking_id>/', views.success_view, name='success_view'),
    path('search/', views.search_flights_view, name='search_flights_view'),
    path('signup/', views.signup_view, name='signup_view'),
    path('login/', views.login_view, name='login_view'),
    path('logout/', views.logout_view, name='logout_view'),
    path('my-bookings/', views.my_bookings_view, name='my_bookings_view'),
    path('api/save-booking/', views.save_booking, name='save_booking'),
]