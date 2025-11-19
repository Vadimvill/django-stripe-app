import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _


class Item(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name=_('ID')
    )
    name = models.CharField(
        _('name'),
        max_length=100,
        null=False
    )
    description = models.CharField(
        _('description'),
        max_length=1024,
        blank=True,
    )
    price = models.DecimalField(
        _('price'),
        max_digits=10,
        decimal_places=2,
        null=False
    )
    created_at = models.DateTimeField(
        _('created at'),
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        _('updated at'),
        auto_now=True
    )


class Order(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name=_('ID')
    )
    items = models.ManyToManyField(
        Item,
        through='OrderItem',
        verbose_name=_('items')
    )
    created_at = models.DateTimeField(
        _('created at'),
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        _('updated at'),
        auto_now=True
    )


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
