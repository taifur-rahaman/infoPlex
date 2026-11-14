"""
bKash orders.

How a sale works:
  1. The student sends money to our bKash number (outside the website).
  2. They submit an Order with the bKash Transaction ID (TrxID).
  3. We check our bKash app, then press "Approve" in the admin panel.
  4. Approving creates the Enrollment, which unlocks the course.
"""
from django.conf import settings
from django.db import models, transaction
from django.utils import timezone

from courses.models import Course, Enrollment


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name="orders")
    amount = models.PositiveIntegerField(help_text="Price in ৳ at the time of purchase.")
    bkash_number = models.CharField("sender bKash number", max_length=20)
    trx_id = models.CharField("bKash TrxID", max_length=30, unique=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    admin_note = models.CharField(max_length=255, blank=True, help_text="Shown to the student if rejected.")
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.pk} {self.user} · {self.course} · ৳{self.amount}"

    @transaction.atomic
    def approve(self):
        self.status = self.Status.APPROVED
        self.reviewed_at = timezone.now()
        self.save(update_fields=["status", "reviewed_at"])
        Enrollment.objects.get_or_create(user=self.user, course=self.course)

    @transaction.atomic
    def reject(self, note=""):
        """Reject the payment. If it had been approved by mistake, access is removed."""
        Enrollment.objects.filter(user=self.user, course=self.course).delete()
        self.status = self.Status.REJECTED
        self.reviewed_at = timezone.now()
        if note:
            self.admin_note = note
        self.save(update_fields=["status", "reviewed_at", "admin_note"])
