from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from courses.models import Course, Enrollment

from .forms import CheckoutForm
from .models import Order


@login_required
def checkout(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)

    if Enrollment.objects.filter(user=request.user, course=course).exists():
        messages.info(request, "You already own this course.")
        return redirect("courses:learn", slug=course.slug)
    if course.is_free:
        return redirect(course)
    pending = Order.objects.filter(user=request.user, course=course, status=Order.Status.PENDING).first()
    if pending:
        return redirect("payments:order", pk=pending.pk)

    form = CheckoutForm(request.POST or None, initial={"bkash_number": request.user.phone})
    if request.method == "POST" and form.is_valid():
        order = form.save(commit=False)
        order.user = request.user
        order.course = course
        order.amount = course.price  # always the server's price, never one sent by the browser
        order.save()
        if not request.user.phone:
            request.user.phone = order.bkash_number
            request.user.save(update_fields=["phone"])
        return redirect("payments:order", pk=order.pk)

    return render(request, "payments/checkout.html", {
        "course": course,
        "form": form,
        "bkash_number": settings.BKASH_NUMBER,
        "bkash_type": settings.BKASH_ACCOUNT_TYPE,
    })


@login_required
def order_detail(request, pk):
    # Filtering by user means students can only ever see their own orders.
    order = get_object_or_404(Order.objects.select_related("course"), pk=pk, user=request.user)
    return render(request, "payments/order.html", {"order": order})
