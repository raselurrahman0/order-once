import uuid

from django.test import TestCase

from .models import Order


class OrderTests(TestCase):
    def post(self, key, size=41):
        return self.client.post("/api/orders", {"size": size}, content_type="application/json",
                                headers={"Idempotency-Key": key})

    def test_repeated_request_saves_one_order(self):
        key = str(uuid.uuid4())
        replies = [self.post(key) for _ in range(5)]
        self.assertEqual([r.status_code for r in replies], [201, 200, 200, 200, 200])
        self.assertEqual(Order.objects.count(), 1)

    def test_new_key_is_a_new_order(self):
        self.post(str(uuid.uuid4()))
        self.post(str(uuid.uuid4()))
        self.assertEqual(Order.objects.count(), 2)

    def test_same_key_different_size_is_rejected(self):
        key = str(uuid.uuid4())
        self.post(key, 41)
        self.assertEqual(self.post(key, 42).status_code, 409)

    def test_bad_input_is_rejected(self):
        self.assertEqual(self.post("abc").status_code, 400)
        self.assertEqual(self.post(str(uuid.uuid4()), 99).status_code, 400)
        self.assertEqual(Order.objects.count(), 0)

    def test_reset_removes_only_own_order(self):
        mine, other = str(uuid.uuid4()), str(uuid.uuid4())
        self.post(mine)
        self.post(other)
        self.client.delete("/api/orders", headers={"Idempotency-Key": mine})
        self.assertEqual([str(o.idempotency_key) for o in Order.objects.all()], [other])
