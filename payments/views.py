from django.conf import settings
from django.views.generic import TemplateView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

import stripe
from .models import Item, Order, OrderItem, Tax
from .utils import CheckoutMixin

stripe.api_key = settings.STRIPE_SECRET_KEY


class ItemDetailView(TemplateView):
    template_name = 'payments/item_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        item_id = self.kwargs['item_id']
        context['item'] = Item.objects.get(id=item_id)
        context['stripe_publishable_key'] = settings.STRIPE_PUBLISHABLE_KEY
        context['fetch_url'] = f'/buy/{item_id}/'
        return context


class OrderDetailView(TemplateView):
    template_name = 'payments/order_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        order_id = self.kwargs['order_id']
        order_items = OrderItem.objects.filter(
            order_id=order_id
        ).select_related('order', 'item')
        items = [oi.item for oi in order_items]
        context['items'] = items
        context['stripe_publishable_key'] = settings.STRIPE_PUBLISHABLE_KEY
        context['fetch_url'] = f'/buy/order/{order_id}/'
        return context


class CreateCheckoutSessionView(CheckoutMixin, APIView):
    def get(self, request, item_id):
        try:
            item = Item.objects.get(id=item_id)
        except Item.DoesNotExist:
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)
        try:
            line_items = self.create_line_items([item])
            return self.create_checkout_session(request, line_items)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class CreateOrderCheckoutSessionView(CheckoutMixin, APIView):
    def get(self, request, order_id):
        try:
            order_items = OrderItem.objects.filter(
                order_id=order_id
            ).select_related('order', 'item')

            if not order_items.exists():
                return Response({'error': 'Order not found or empty'}, status=status.HTTP_404_NOT_FOUND)

            order = Order.objects.filter(id=order_id).prefetch_related(
                'discounts', 'taxes'
            ).first()
            items = [oi.item for oi in order_items]
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        try:
            tax_rate_ids = self.create_tax_rate_ids(order.taxes.all())
            line_items = self.create_line_items(items, tax_rate_ids)
            discounts = self.create_discounts_lines(order.discounts.all())
            return self.create_checkout_session(request, line_items, discounts)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
