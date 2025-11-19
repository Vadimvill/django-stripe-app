"""
URL configuration for stripe project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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

from payments.views import CreateCheckoutSessionView, ItemDetailView, CreateOrderCheckoutSessionView, OrderDetailView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('buy/<uuid:item_id>/', CreateCheckoutSessionView.as_view(), name='buy_item'),
    path('buy/order/<uuid:order_id>/', CreateOrderCheckoutSessionView.as_view(), name='buy_order'),
    path('item/<uuid:item_id>/', ItemDetailView.as_view(), name='item_detail'),
    path('order/<uuid:order_id>/', OrderDetailView.as_view(), name='order_detail'),
]
