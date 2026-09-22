from django.contrib import admin
from .models import Destination, Booking, Review, Payment, ContactMessage

@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ('title', 'service_type', 'price', 'rating')
    search_fields = ('title', 'description', 'service_type')
    list_filter = ('service_type',)

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'user_email', 'service_type', 'title', 'price', 'date', 'created_at')
    search_fields = ('user__username', 'user_email', 'title', 'source', 'destination')
    list_filter = ('service_type', 'created_at')

    # Automatically sets the user when created from the admin panel
    def save_model(self, request, obj, form, change):
        if not obj.pk and hasattr(obj, 'user') and not obj.user:
            obj.user = request.user
        super().save_model(request, obj, form, change)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'destination_name', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('destination_name', 'comment', 'user__username')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('booking_id', 'amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('booking_id', 'razorpay_payment_id')

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'submitted_at', 'is_resolved')
    list_filter = ('is_resolved', 'submitted_at')
    search_fields = ('name', 'email', 'message')