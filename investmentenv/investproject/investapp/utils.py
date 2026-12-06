from .models import Investment, Wallet, Transaction
from django.utils import timezone

def run_investment_profit():

    investments = Investment.objects.filter(status="active")

    for inv in investments:

        # Check if investment is still active
        if timezone.now() >= inv.end_date:

            # Calculate total profit
            profit = inv.amount * (inv.plan.roi_percent / 100)

            wallet = Wallet.objects.get(user=inv.user)

            # Add profit
            wallet.balance += profit
            wallet.save()

            # Record transaction
            Transaction.objects.create(
                user=inv.user,
                amount=profit,
                transaction_type="profit",
                status="completed",
                description=f"Profit from {inv.plan.name}"
            )

            # Close investment
            inv.status = "completed"
            inv.profit = profit
            inv.save()