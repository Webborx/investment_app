from django.shortcuts import render,redirect,get_object_or_404
from django.http import HttpResponse
# import requests
from django.template import loader
from .forms import RegisterForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth import authenticate,login,logout
# for  creating wallet automatically
from django.db.models.signals import post_save
from django.dispatch import receiver
# for dashboard
from django.contrib.auth.decorators import login_required
from .models import Wallet, Transaction,InvestmentPlan, Investment,UserProfile
from decimal import Decimal
from django.contrib import messages
from .decorators import unauthenticated_user
from django.utils import timezone
import pytz



# # for  creating wallet automatically(the function)
# @receiver(post_save, sender=User)
# def create_wallet(sender, instance, created, **kwargs):
#     if created:
#         Wallet.objects.create(user=instance)


# Create your views here.
# landing page views
@unauthenticated_user
def investpage(request):
    template= "investment.html"


    return render(request,template)

@login_required(login_url='login')
def transaction(request):
    transactions = Transaction.objects.filter(user=request.user).order_by("-date")[:10]
    template= "transaction.html"
    plan_id=1
    plan = get_object_or_404(InvestmentPlan, id=plan_id)



    context = {
        "transactions": transactions,
         "plan":plan,

    }


    return render(request,template, context)



# register views
@unauthenticated_user
def register(request):

    if request.method == "POST":

        form = RegisterForm(request.POST)

        email = request.POST.get("email")
        password = request.POST.get("password")

        if form.is_valid():

            user = User.objects.create_user(
                username=email,
                email=email,
                password=password
            )

            profile = form.save(commit=False)
            profile.user = user
            profile.save()

            return redirect("login")

    else:
        form = RegisterForm()

    return render(request,"register.html",{"form":form})



# dashboard

@login_required(login_url='login')
def dashboard(request):
    plan_id=1

    wallet = Wallet.objects.get(user=request.user)
    transactions = Transaction.objects.filter(user=request.user).order_by("-date")[:10]
    investments = Investment.objects.filter(user=request.user)
    plan = get_object_or_404(InvestmentPlan, id=plan_id)
    # profile = request.user.userprofile
    # tz=pytz.timezone(profile.timezone)
    current_time =timezone.now().astimezone()
    

    context = {
        # "profile":profile,
        "current_time":current_time,
        "wallet": wallet,
        "transactions": transactions,
        "investments":investments,
        "plan":plan
    }

    return render(request, "dashboard.html", context,)



# manipulating user

def superuser_required(view_func):
    return user_passes_test(lambda u: u.is_superuser)(view_func)



# impersonating user
@superuser_required
def login_as_user(request, user_id):
    user = get_object_or_404(User, id=user_id)

    # login as that user
    login(request, user)

    return redirect("dashboard")




# users login page
@unauthenticated_user
def user_login(request):

    if request.method == "POST":

        email = request.POST.get("email")
        password = request.POST.get("password")

        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")

        else:
            return render(request, "login.html", {"error":"Invalid login details"})

    return render(request, "login.html")



# Asset  purchase
def buyAsset(request):
    templates="buyAsset.html"

    return render( request,templates)




# deposit views

@login_required(login_url='login')
def deposit(request):

    wallet = Wallet.objects.get(user=request.user)

    if request.method == "POST":

        amount = request.POST.get("amount")
        proof = request.FILES.get("proof")
       



        Transaction.objects.create(
            user=request.user,
            amount=amount,
            transaction_type="deposit",
            status="pending",
            description=f"Deposit of ${amount} initiated",
            proof=proof
        )

        return redirect("dashboard")

    return render(request, "deposit.html", {"wallet": wallet})




# withdrawal views
@login_required(login_url='login')
def withdraw(request):

    wallet = Wallet.objects.get(user=request.user)
    investments = Investment.objects.filter(user=request.user)

    if request.method == "POST":

        amount = float(request.POST.get("amount"))
        address = request.POST.get("address")

        # Prevent overdrawing
        if amount > float(wallet.balance):
            return render(request, "withdraw.html", {
                "wallet": wallet,
                "error": "Insufficient balance"
            })

        Transaction.objects.create(
            user=request.user,
            amount=amount,
            transaction_type="withdrawal",
            status="pending",
            description=f"Withdrawal of ${amount}",
            withdrawal_address= address
        )

        
        return redirect("dashboard")
    context= {"wallet":wallet,
              "investments":investments}
    
    

    return render(request, "withdraw.html",context)




# invest view
# @login_required
# def invest(request, plan_id):

#     plan = get_object_or_404(InvestmentPlan, id=plan_id)
#     wallet = Wallet.objects.get(user=request.user)
#     investments = Investment.objects.filter(user=request.user)

#     if request.method == "POST":

#         amount = float(request.POST.get("amount"))

#         # Validate amount
#         if amount < float(plan.min_amount) or amount > float(plan.max_amount):
#             return redirect("dashboard")

#         if amount > float(wallet.balance):
#             return redirect("dashboard")

#         # Deduct money
#         wallet.balance -= amount
#         wallet.save()

#         # Create investment
#         Investment.objects.create(
#             user=request.user,
#             plan=plan,
#             amount=amount
#         )

#         # Record transaction
#         Transaction.objects.create(
#             user=request.user,
#             amount=amount,
#             transaction_type="investment",
#             status="completed",
#             description=f"Invested in {plan.name}"
#         )

#         return redirect("dashboard")
#     context={"plan":plan,
#              "wallet":wallet,
#              "investments":investments,

#     }
#     return render(request, context, "buyAsset.html")



def invest(request, plan_id):

    if request.method == "POST":

        print("INVEST VIEW HIT")
        print(request.POST)

        plan = get_object_or_404(InvestmentPlan, id=plan_id)
        wallet = Wallet.objects.get(user=request.user)

        amount = request.POST.get("amount")

        if not amount:
            return redirect("buyAsset", plan_id=plan.id)

        amount = Decimal(amount)
        print("before:",wallet.balance)

        if amount > wallet.balance:
            messages.error(request, 'your wallet balance is low')
            return redirect("buyAsset", plan_id=plan.id)
        

        # Deduct balance
        # wallet.balance -= amount
        # wallet.save()
        print("after:", wallet.balance)

        # Create investment
        Investment.objects.create(
            user=request.user,
            plan=plan,
            amount=amount
        )
        messages.success(request, f"You invested ${amount} successfully!")
        # messages.error(request, "Insufficient balance")
        
        # Transaction log
        Transaction.objects.create(
            user=request.user,
            amount=amount,
            transaction_type="investment",
            status="completed",
            description=f"Inv in {plan.name}"
        )

    return redirect("buyAsset", plan_id=plan_id)



@login_required(login_url='login')
def buyAsset(request, plan_id):

    plan = get_object_or_404(InvestmentPlan, id=plan_id)
    wallet = Wallet.objects.get(user=request.user)
    investments = Investment.objects.filter(user=request.user)

    return render(request, "buyAsset.html", {
        "plan": plan,
        "wallet": wallet,
        "investments": investments
    })


@unauthenticated_user
def About(request):
    template="About.html"

    return render(request,template)

@unauthenticated_user
def Privacy(request):
    template="privacy.html"

    return render(request,template)


@unauthenticated_user
def risk(request):
    template="risk.html"

    return render(request,template)


def logoutuser(request):
    logout(request)
    return redirect("login")


def changeps(request):
    template="changeps.html"

    return render(request,template)


def profile(request):
    
    template="profile.html"

    return render(request,template)









