import stripe
from rest_framework import status
from rest_framework.response import Response


class CheckoutMixin:
    def create_line_items(self, items, tax_rate_ids):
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
                    'tax_rates': tax_rate_ids
                },
            )
        return line_items

    def create_discounts_lines(self, discounts_items):
        if discounts_items:
            discounts = []
            for discount in discounts_items:
                if discount.type == 'fixed':
                    discounts.append({
                        'coupon': stripe.Coupon.create(
                            amount_off=int(discount.value * 100),
                            currency='usd',
                            duration='once'
                        ).id
                    })
                else:
                    discounts.append({
                        'coupon': stripe.Coupon.create(
                            percent_off=float(discount.value),
                            duration='once'
                        ).id
                    })
            return discounts
        return None

    def create_tax_rate_ids(self, taxes):
        if taxes:
            tax_rates = []
            for tax in taxes:
                tax_rates.append(
                    stripe.TaxRate.create(
                        display_name=tax.name,
                        percentage=tax.rate,
                        inclusive=False,
                    )
                )
            return [tx.id for tx in tax_rates]
        return None

    def create_checkout_session(self, request, line_items, discounts):
        session_data = {
            'payment_method_types': ['card'],
            'line_items': line_items,
            'mode': 'payment',
            'success_url': request.build_absolute_uri('/success/') + '?session_id={CHECKOUT_SESSION_ID}',
            'cancel_url': request.build_absolute_uri('/cancel/'),
        }
        if discounts:
            session_data['discounts'] = discounts

        checkout_session = stripe.checkout.Session.create(**session_data)
        return Response({'id': checkout_session.id, 'url': checkout_session.url}, status=status.HTTP_200_OK)
