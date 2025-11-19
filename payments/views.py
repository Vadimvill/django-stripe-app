from django.conf import settings
from django.views.generic import TemplateView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

import stripe
from .models import Item

stripe.api_key = settings.STRIPE_SECRET_KEY


class ItemDetailView(TemplateView):
    template_name = 'payments/item_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        item_id = self.kwargs['item_id']
        context['item'] = Item.objects.get(id=item_id)
        context['stripe_publishable_key'] = settings.STRIPE_PUBLISHABLE_KEY
        return context


class CreateCheckoutSessionView(APIView):
    def get(self, request, item_id):
        try:
            item = Item.objects.get(id=item_id)
        except Item.DoesNotExist:
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)
        try:
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[
                    {
                        'price_data': {
                            'currency': 'usd',
                            'product_data': {
                                'name': item.name,
                                'description': item.description,
                            },
                            'unit_amount': int(item.price * 100),
                        },
                        'quantity': 1,
                    },
                ],
                mode='payment',
                success_url='https://home.com',
                cancel_url='https://home.com',
            )
            return Response({'id': checkout_session.id, 'url': checkout_session.url}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


def success_page(request):
    return {'msg': 'success'}


def cancel_page(request):
    return {'msg': 'cancel'}
