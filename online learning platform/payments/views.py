import stripe
from django.conf import settings
from django.shortcuts import redirect, get_object_or_404, render
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse, JsonResponse
from courses.models import Course, Enrollment
from .models import Payment
from django.urls import reverse
from django.contrib.auth.mixins import LoginRequiredMixin

stripe.api_key = settings.STRIPE_SECRET_KEY

from django.utils import timezone

class CreateCheckoutSessionView(LoginRequiredMixin, View):
    def post(self, request, course_id):
        course = get_object_or_404(Course, id=course_id)
        
        # Check if already enrolled
        if Enrollment.objects.filter(student=request.user, course=course).exists():
            return redirect('courses:course_detail', slug=course.slug)

        # For free courses, enroll directly
        if course.price <= 0:
            Enrollment.objects.get_or_create(student=request.user, course=course)
            return redirect('courses:course_detail', slug=course.slug)

        # Stripe session creation
        if settings.STRIPE_SECRET_KEY == 'sk_test_placeholder':
            # Demo Mode: Redirect to simulated checkout page
            payment = Payment.objects.create(
                user=request.user,
                course=course,
                stripe_checkout_id=f"sim_{request.user.id}_{course.id}_{int(timezone.now().timestamp())}",
                amount=course.price,
                status='pending'
            )
            return redirect('payments:checkout', payment_id=payment.id)

        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[
                {
                    'price_data': {
                        'currency': settings.CURRENCY,
                        'product_data': {
                            'name': course.title,
                        },
                        'unit_amount': int(course.price * 100),
                    },
                    'quantity': 1,
                },
            ],
            mode='payment',
            success_url=request.build_absolute_uri(reverse('payments:success')) + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=request.build_absolute_uri(reverse('payments:cancel')),
            metadata={
                'course_id': course.id,
                'user_id': request.user.id
            }
        )

        Payment.objects.create(
            user=request.user,
            course=course,
            stripe_checkout_id=checkout_session.id,
            amount=course.price,
            status='pending'
        )

        return redirect(checkout_session.url, code=303)


class CheckoutView(LoginRequiredMixin, View):
    def get(self, request, payment_id):
        payment = get_object_or_404(Payment, id=payment_id, user=request.user, status='pending')
        return render(request, 'payments/checkout.html', {
            'payment': payment,
            'course': payment.course,
            'stripe_public_key': settings.STRIPE_PUBLIC_KEY
        })

    def post(self, request, payment_id):
        payment = get_object_or_404(Payment, id=payment_id, user=request.user, status='pending')
        payment_method = request.POST.get('payment_method', 'card')
        
        # Simulate payment processing
        payment.status = 'completed'
        payment.payment_method = payment_method
        payment.save()
        
        # Create enrollment
        Enrollment.objects.get_or_create(student=request.user, course=payment.course)
        
        return redirect(reverse('payments:success') + f"?session_id={payment.stripe_checkout_id}")


class PaymentSuccessView(LoginRequiredMixin, View):
    def get(self, request):
        session_id = request.GET.get('session_id')
        if session_id:
            payment = get_object_or_404(Payment, stripe_checkout_id=session_id)
            payment.status = 'completed'
            payment.save()
            
            # Ensure enrollment is created
            Enrollment.objects.get_or_create(student=payment.user, course=payment.course)
            
            return render(request, 'payments/success.html', {'course': payment.course})
        return redirect('courses:course_list')

class PaymentCancelView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, 'payments/cancel.html')

class PaymentDetailView(LoginRequiredMixin, View):
    def get(self, request, payment_id):
        payment = get_object_or_404(Payment, id=payment_id, user=request.user)
        return render(request, 'payments/payment_detail.html', {'payment': payment})

@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    event = None

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError as e:
        return HttpResponse(status=400)

    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        
        # Fulfill the purchase
        user_id = session.get('metadata').get('user_id')
        course_id = session.get('metadata').get('course_id')
        
        from django.contrib.auth.models import User
        user = User.objects.get(id=user_id)
        course = Course.objects.get(id=course_id)
        
        payment = Payment.objects.filter(stripe_checkout_id=session.id).first()
        if payment:
            payment.status = 'completed'
            payment.save()
        
        Enrollment.objects.get_or_create(student=user, course=course)

    return HttpResponse(status=200)
