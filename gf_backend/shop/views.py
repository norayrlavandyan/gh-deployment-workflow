from django.views.generic import TemplateView
from rest_framework import permissions, viewsets
from rest_framework.response import Response

from .models import Order, Product
from .serializers import OrderCreateSerializer, OrderSerializer, ProductSerializer


class FrontendView(TemplateView):
    """Սպասարկում է grigoryansflowers.html-ը `/`-ի դեպքում։"""
    template_name = "shop/index.html"


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    GET /api/products/            — ցուցակ (միայն in_stock, եթե հարց. param stock=all չկա)
    GET /api/products/?category=Ծաղկեփնջեր&occasion=Սիրային&max_price=20000&q=վարդ
    GET /api/products/<id>/       — մեկ ապրանք
    Ապրանքի ավելացում/խմբագրում/ջնջում արվում է Django admin-ում (/admin/).
    """
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Product.objects.all()
        params = self.request.query_params
        if params.get("stock") != "all":
            qs = qs.filter(in_stock=True)
        if category := params.get("category"):
            qs = qs.filter(category=category)
        if occasion := params.get("occasion"):
            qs = qs.filter(occasion=occasion)
        if max_price := params.get("max_price"):
            qs = qs.filter(price__lte=max_price)
        if q := params.get("q"):
            qs = qs.filter(name__icontains=q)
        return qs


class OrderViewSet(viewsets.ModelViewSet):
    """
    POST /api/orders/   — գնորդը ստեղծում է պատվեր (cart + կոնտակտային տվյալներ)
    GET  /api/orders/   — պատվերների ցանկ (production-ում սահմանափակեք admin-ով, տես README)
    PATCH /api/orders/<id>/ — կարգավիճակի փոփոխում
    """
    queryset = Order.objects.all().prefetch_related("items")
    permission_classes = [permissions.AllowAny]  # production-ում list/update → IsAdminUser

    def get_serializer_class(self):
        if self.action == "create":
            return OrderCreateSerializer
        return OrderSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(OrderSerializer(order).data, status=201)
