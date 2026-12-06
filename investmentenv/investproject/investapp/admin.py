from django.contrib import admin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import Wallet, Transaction
from .models import InvestmentPlan, Investment



# Admin Control (Wallet Address Editable)
# admin.site.register(Transaction)



admin.site.register(InvestmentPlan)
admin.site.register(Investment)

@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("user", "balance", "wallet_address")



# for logging in wihtout password for admin
class UserAdmin(admin.ModelAdmin):

    list_display = ("username", "email", "impersonate_user")

    def impersonate_user(self, obj):
        return format_html(
            '<a href="/admin/login-as-user/{}/">Login As User</a>',
            obj.id
        )

    impersonate_user.short_description = "Login As"


admin.site.unregister(User)
admin.site.register(User, UserAdmin)







@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):

    list_display = ("user", "transaction_type", "amount", "status", "date","proof")

    list_filter = ("status", "transaction_type")

    search_fields = ("user__username",)

    list_editable = ("status",)

    ordering = ("-date",)

    fieldsets = (
        ("User Info", {
            "fields": ("user",)
        }),

        ("Transaction Details", {
            "fields": ("transaction_type", "amount", "status", "description")
        }),

        ("Time Control", {
            "fields": ("date",)
        }),
    )

    # def save_model(self, request, obj, form, change):

    #  if change:  # means this object already exists
    #     old_obj = Transaction.objects.get(pk=obj.pk)  # 👈 THIS IS old_obj

    #     if old_obj.status !="completed" and obj.status == "completed":
    #     # if obj.status == "completed":

    #        wallet = Wallet.objects.get(user=obj.user)

    #        if obj.transaction_type == "deposit":
    #            wallet.balance += obj.amount

    #        elif obj.transaction_type == "withdrawal":
    #              wallet.balance -= obj.amount

    #        wallet.save()

    #     super().save_model(request, obj, form, change)


    def save_model(self, request, obj, form, change):

            if change:  # means this object already exists

                old_obj = Transaction.objects.get(pk=obj.pk)  # 👈 THIS IS old_obj

                if old_obj.status != "completed" and obj.status == "completed":

                    wallet = Wallet.objects.get(user=obj.user)

                    if obj.transaction_type == "deposit":
                        wallet.balance += obj.amount

                    elif obj.transaction_type == "withdrawal":
                        wallet.balance -= obj.amount

                    wallet.save()

            else:
                # New transaction being created
                if obj.status == "completed":

                    wallet = Wallet.objects.get(user=obj.user)

                    if obj.transaction_type == "deposit":
                        wallet.balance += obj.amount

                    elif obj.transaction_type == "withdrawal":
                        wallet.balance -= obj.amount

                    wallet.save()

            super().save_model(request, obj, form, change)









