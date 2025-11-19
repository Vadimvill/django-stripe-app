from django import template

register = template.Library()


@register.inclusion_tag('payments/item_card.html')
def render_item_card(item):
    return {
        'item': item,
    }


@register.inclusion_tag('payments/button_script.html')
def button_script(fetch_url, stripe_publishable_key):
    return {
        'fetch_url': fetch_url,
        'stripe_publishable_key': stripe_publishable_key
    }
