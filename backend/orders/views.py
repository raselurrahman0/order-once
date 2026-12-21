import json
import time
import uuid

from django.conf import settings
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Order

PRICE = 2450  # the server decides the price, never the browser
SIZES = {39, 40, 41, 42, 43}


# No login or cookies in this demo, so there is no CSRF session to protect.
@csrf_exempt
def orders(request):
    if request.method == "GET":
        return JsonResponse({"count": Order.objects.count()})
    if request.method == "DELETE":
        # Reset: removes only the order that belongs to this browser's key.
        try:
            key = uuid.UUID(request.headers.get("Idempotency-Key", ""))
        except ValueError:
            return JsonResponse({"error": "Invalid key"}, status=400)
        Order.objects.filter(idempotency_key=key).delete()
        return JsonResponse({"reset": True})
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    try:
        key = uuid.UUID(request.headers.get("Idempotency-Key", ""))
        size = json.loads(request.body)["size"]
        if size not in SIZES:
            raise ValueError
    except (ValueError, KeyError, TypeError):
        return JsonResponse({"error": "Invalid order request"}, status=400)

    # Insert first. "Check, then insert" would let two simultaneous
    # requests both pass the check.
    try:
        with transaction.atomic():
            order = Order.objects.create(idempotency_key=key, size=size, price=PRICE)
        created = True
    except IntegrityError:
        order = Order.objects.get(idempotency_key=key)
        created = False
        if order.size != size:
            return JsonResponse({"error": "Key already used for another order"}, status=409)

    # Testing aid: the order is saved, but the reply arrives late.
    if request.headers.get("X-Test-Slow"):
        time.sleep(5)

    data = {"id": order.id, "size": order.size, "price": order.price}
    return JsonResponse({"order": data, "duplicate": not created},
                        status=201 if created else 200)
