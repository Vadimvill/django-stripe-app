import stripe
from rest_framework import status
from rest_framework.response import Response


class CheckoutMixin:
    def create_line_items(self, items):
        line_items = []
        for item_obj in items:
            line_items.append(
                {
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': item_obj.name,
                            'description': item_obj.description,
                        },
                        'unit_amount': int(item_obj.price * 100),
                    },
                    'quantity': 1,
                },
            )
        return line_items

    def create_checkout_session(self, request, line_items):
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=line_items,
            mode='payment',
            success_url=request.build_absolute_uri('/success/') + '?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.build_absolute_uri('/cancel/'),
        )
        return Response({'id': checkout_session.id, 'url': checkout_session.url}, status=status.HTTP_200_OK)
