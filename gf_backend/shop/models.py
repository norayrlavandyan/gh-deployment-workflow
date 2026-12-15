from django.core.validators import MinValueValidator
from django.db import models


class Category(models.TextChoices):
    BOUQUETS = "Ծաղկեփնջեր", "Ծաղկեփնջեր"
    COMPOSITIONS = "Կոմպոզիցիաներ", "Կոմպոզիցիաներ"
    PLANTS = "Բույսեր", "Բույսեր"
    GIFTS = "Նվերներ", "Նվերներ"


class Occasion(models.TextChoices):
    EVERYDAY = "Ամեն օր", "Ամեն օր"
    BIRTHDAY = "Ծննդյան օր", "Ծննդյան օր"
    ROMANTIC = "Սիրային", "Սիրային"
    WEDDING = "Հարսանիք", "Հարսանիք"
    THANKS = "Շնորհակալություն", "Շնորհակալություն"


class Product(models.Model):
    name = models.CharField("Անուն", max_length=200)
    category = models.CharField("Կատեգորիա", max_length=50, choices=Category.choices)
    occasion = models.CharField("Առիթ", max_length=50, choices=Occasion.choices, blank=True)
    price = models.PositiveIntegerField("Գին (֏)", validators=[MinValueValidator(0)])
    description = models.TextField("Նկարագրություն", blank=True)
    emoji = models.CharField("Էմոջի (եթե նկար չկա)", max_length=8, default="💐", blank=True)
    image = models.ImageField("Նկար", upload_to="products/", blank=True, null=True)
    in_stock = models.BooleanField("Առկա է", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Ապրանք"
        verbose_name_plural = "Ապրանքներ"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "Նոր", "Նոր"
        CONFIRMED = "Հաստատված", "Հաստատված"
        DELIVERING = "Առաքման մեջ", "Առաքման մեջ"
        DELIVERED = "Առաքված", "Առաքված"
        CANCELLED = "Չեղարկված", "Չեղարկված"

    class Payment(models.TextChoices):
        CASH = "Կանխիկ՝ առաքման ժամանակ", "Կանխիկ՝ առաքման ժամանակ"
        CARD_ON_DELIVERY = "Քարտով՝ առաքման ժամանակ", "Քարտով՝ առաքման ժամանակ"
        ONLINE = "Առցանց վճարում (շուտով)", "Առցանց վճարում (շուտով)"

    status = models.CharField("Կարգավիճակ", max_length=20, choices=Status.choices, default=Status.NEW)

    receiver_name = models.CharField("Ստացողի անուն", max_length=150)
    receiver_phone = models.CharField("Ստացողի հեռախոս", max_length=30)
    sender_phone = models.CharField("Ձեր հեռախոսը", max_length=30, blank=True)

    address = models.CharField("Առաքման հասցե", max_length=300)
    delivery_date = models.DateField("Առաքման ամսաթիվ")
    delivery_slot = models.CharField("Առաքման ժամ", max_length=50, blank=True)
    card_text = models.TextField("Բացիկի տեքստ", blank=True)
    payment_method = models.CharField("Վճարման եղանակ", max_length=50, choices=Payment.choices, default=Payment.CASH)

    subtotal = models.PositiveIntegerField("Ապրանքների գումար (֏)", default=0)
    delivery_fee = models.PositiveIntegerField("Առաքման գին (֏)", default=0)
    total = models.PositiveIntegerField("Ընդամենը (֏)", default=0)

    created_at = models.DateTimeField("Ստեղծվել է", auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Պատվեր"
        verbose_name_plural = "Պատվերներ"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Պատվեր #{self.pk} — {self.receiver_name}"

    def recalc_totals(self):
        self.subtotal = sum(i.price * i.qty for i in self.items.all())
        self.total = self.subtotal + self.delivery_fee
        self.save(update_fields=["subtotal", "total"])


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE, verbose_name="Պատվեր")
    product = models.ForeignKey(Product, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Ապրանք")
    # Snapshot-ում ենք անունն ու գինը, որ ապրանքի հետագա փոփոխությունը հին պատվերները չփոխի
    name = models.CharField("Անուն", max_length=200)
    price = models.PositiveIntegerField("Գին (֏)")
    qty = models.PositiveIntegerField("Քանակ", validators=[MinValueValidator(1)], default=1)

    class Meta:
        verbose_name = "Պատվերի տող"
        verbose_name_plural = "Պատվերի տողեր"

    def __str__(self):
        return f"{self.name} × {self.qty}"

    @property
    def line_total(self):
        return self.price * self.qty
