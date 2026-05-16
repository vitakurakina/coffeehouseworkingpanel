"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from managment.views import login_view, worker_panel, logout_view, get_client_info, complete_order

urlpatterns = [
    path('admin/', admin.site.urls),

    path('login/', login_view, name='login'),
    path('panel/', worker_panel, name='panel'),
    path('panel/<str:tab_name>/', worker_panel, name='panel_tab'),
    path('logout/', logout_view, name='logout'),
    path('api/get_client/', get_client_info, name='get_client'),
    path('api/complete_order/', complete_order, name='complete_order'),
]
