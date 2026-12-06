from django.urls import path 
from . import views 



urlpatterns=[
    
    path('', views.investpage, name="investpage"),
    path("register/", views.register,name="register"),
    path("dashboard/", views.dashboard,name="dashboard"),
    path("admin/login-as-user/<int:user_id>/", views.login_as_user, name="login_as_user"),
    path("login/",views.user_login, name="login"),
    path("buyAsset/<int:plan_id>/", views.buyAsset, name="buyAsset"),
    path("deposit/", views.deposit, name="deposit"),
    path("withdraw/", views.withdraw, name="withdraw"),
    path("About/", views.About, name="About"),
    path("risk/", views.risk, name="risk"),
    path("privacy/", views.Privacy, name="privacy"),
    path("transaction/", views.transaction, name="transaction"),
    path("invest/<int:plan_id>/", views.invest, name="invest"),
    path('logout',views.logoutuser, name="logout"),
    path('changeps',views.changeps, name="changeps"),
    path('profile',views.profile, name="profile")
          
            ]


