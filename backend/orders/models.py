from django.db import models


class Order(models.Model):
    # unique=True is the real guarantee: the database itself refuses a second row.
    idempotency_key = models.UUIDField(unique=True)
    size = models.PositiveSmallIntegerField()
    price = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
