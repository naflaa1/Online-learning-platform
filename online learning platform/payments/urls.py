from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('create-checkout-session/<int:course_id>/', views.CreateCheckoutSessionView.as_view(), name='create_checkout_session'),
    path('checkout/<int:payment_id>/', views.CheckoutView.as_view(), name='checkout'),
    path('success/', views.PaymentSuccessView.as_view(), name='success'),

    path('cancel/', views.PaymentCancelView.as_view(), name='cancel'),
    path('detail/<int:payment_id>/', views.PaymentDetailView.as_view(), name='payment_detail'),
    path('webhook/', views.stripe_webhook, name='stripe_webhook'),
]
