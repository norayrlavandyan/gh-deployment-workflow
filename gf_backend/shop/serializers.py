from rest_framework import serializers

from .models import Order, OrderItem, Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id", "name", "category", "occasion", "price",
            "description", "emoji", "image", "in_stock",
        ]


class OrderItemInputSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    qty = serializers.IntegerField(min_value=1)


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["id", "product", "name", "price", "qty"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id", "status", "receiver_name", "receiver_phone", "sender_phone",
            "address", "delivery_date", "delivery_slot", "card_text",
            "payment_method", "subtotal", "delivery_fee", "total",
            "created_at", "items",
        ]
        read_only_fields = ["id", "status", "subtotal", "delivery_fee", "total", "created_at"]


class OrderCreateSerializer(serializers.Serializer):
    """Ընդունում է cart-ը frontend-ի ձևաչափով և ստեղծում Order + OrderItem-ներ։"""
    items = OrderItemInputSerializer(many=True)
    receiver_name = serializers.CharField(max_length=150)
    receiver_phone = serializers.CharField(max_length=30)
    sender_phone = serializers.CharField(max_length=30, required=False, allow_blank=True)
    address = serializers.CharField(max_length=300)
    delivery_date = serializers.DateField()
    delivery_slot = serializers.CharField(max_length=50, required=False, allow_blank=True)
    card_text = serializers.CharField(required=False, allow_blank=True)
    payment_method = serializers.ChoiceField(choices=Order.Payment.choices, required=False)

    FREE_DELIVERY_FROM = 20000
    DELIVERY_FEE = 1500

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError("Զամբյուղը դատարկ է։")
        return value

    def create(self, validated_data):
        items_data = validated_data.pop("items")
        product_ids = [i["id"] for i in items_data]
        products = {p.id: p for p in Product.objects.filter(id__in=product_ids)}

        order = Order.objects.create(
            delivery_fee=0,  # հաշվարկվում է ներքևում
            **validated_data,
        )

        subtotal = 0
        for item in items_data:
            product = products.get(item["id"])
            if not product:
                continue
            OrderItem.objects.create(
                order=order, product=product,
                name=product.name, price=product.price, qty=item["qty"],
            )
            subtotal += product.price * item["qty"]

        delivery_fee = 0 if subtotal >= self.FREE_DELIVERY_FROM else self.DELIVERY_FEE
        order.subtotal = subtotal
        order.delivery_fee = delivery_fee
        order.total = subtotal + delivery_fee
        order.save(update_fields=["subtotal", "delivery_fee", "total"])

        # TODO: այստեղ ուղարկեք ծանուցում (Telegram/Email) ադմինին՝ shop/notifications.py-ում
        try:
            from .notifications import notify_new_order
            notify_new_order(order)
        except Exception:
            pass

        return order
