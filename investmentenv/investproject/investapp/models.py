from datetime import timedelta
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from PIL import Image
from decimal import Decimal



class UserProfile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    first_name = models.CharField(max_length=100)
    second_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    mothers_name = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    mothers_maiden_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    email=models.EmailField(null=False)
    
   
    
    
    
    def __str__(self):
        return self.user.username



# wallet  model for address and balance
class Wallet(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    wallet_address = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} Wallet"




# models for transactions and editing
class Transaction(models.Model):

    TRANSACTION_TYPES = (
        ("deposit", "Deposit"),
        ("withdrawal", "Withdrawal"),
        ("investment", "Investment"),
        ("profit", "Profit"),
    )

    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    amount = models.DecimalField(max_digits=12, decimal_places=2)

    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")

    description = models.TextField(blank=True, null=True)

    date = models.DateTimeField(default=timezone.now)  # editable

    proof = models.ImageField(upload_to="deposits/", blank=True, null=True)

    withdrawal_address = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.transaction_type} - {self.amount}"



# iinvestment plan model
class InvestmentPlan(models.Model):

    name = models.CharField(max_length=100)

    min_amount = models.DecimalField(max_digits=12, decimal_places=2)
    max_amount = models.DecimalField(max_digits=12, decimal_places=2)

    roi_percent = models.FloatField()  # e.g 10 = 10%

    duration_days = models.IntegerField()  # e.g 7 days

    def __str__(self):
        return self.name
    


# investment model
class Investment(models.Model):

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    plan = models.ForeignKey(InvestmentPlan, on_delete=models.CASCADE)

    amount = models.DecimalField(max_digits=12, decimal_places=2)

    profit = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(blank=True, null=True)

    status = models.CharField(max_length=20, default="active")

    def save(self, *args, **kwargs):

        # Set end_date automatically
        if not self.end_date:
            self.end_date = timezone.now() + timedelta(days=self.plan.duration_days)

        # Deduct balance (your previous logic)
        if not self.pk:
            wallet = Wallet.objects.get(user=self.user)

            if wallet.balance < self.amount:
                from django.core.exceptions import ValidationError
                raise ValidationError("Insufficient balance")

            wallet.balance -= self.amount
            wallet.save()

        super().save(*args, **kwargs)
    def __str__(self):
        return f"{self.user.username} - {self.plan.name}"
    # def save(self, *args, **kwargs):

    #     if not self.end_date:
    #         self.end_date = timezone.now() + timedelta(days=self.plan.duration_days)

    #     super().save(*args, **kwargs)

    # def __str__(self):
    #     return f"{self.user.username} - {self.plan.name}"