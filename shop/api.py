from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework import serializers
from rest_framework import status

from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate

from django.db.models import Avg, Count, Max, Min, Sum, DecimalField, F

from django.http import FileResponse
from openpyxl import Workbook

from shop.models import Profile, Product, Picture, OrderItem, Order, SubscriptionLog, FlowerCategory
from shop.serializers import ProductSerializer, PictureSerializer, OrderItemSerializer, OrderSerializer, SubscriptionLogSerializer, FlowerCategorySerializer
from shop.permissions import TotpRequired

import datetime
import pyotp

from decimal import Decimal
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework.permissions import IsAuthenticated

import calendar

ROLE_NAMES = {
    0: "Не определена",
    1: "Менеджер",
    2: "Покупатель",
}
def add_months(day, months):
    index = day.month - 1 + months
    year, month = day.year + index // 12, index % 12 + 1
    return day.replace(year=year, month=month, day=min(day.day, calendar.monthrange(year, month)[1]))

class OwnerFilterMixin:
    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user

        if not user.is_authenticated:
            return qs.none()

        if user.is_superuser or user.profile.role == Profile.Role.manager:
            user_id = self.request.query_params.get('user')
            if user_id:
                qs = qs.filter(user_id=user_id)
            return qs

        return qs.filter(user=user)
    
class ProductViewSet(mixins.CreateModelMixin, 
                    mixins.UpdateModelMixin, 
                    mixins.RetrieveModelMixin, 
                    mixins.DestroyModelMixin, 
                    mixins.ListModelMixin, 
                    GenericViewSet):
    queryset = Product.objects.all().prefetch_related("images")
    serializer_class = ProductSerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy', 'clear_image'):
            return [TotpRequired()]
        return super().get_permissions()


    class StatsSerializer(serializers.Serializer):
        count=serializers.IntegerField()
        avg_price=serializers.FloatField()
        min_price=serializers.FloatField()
        max_price=serializers.FloatField()
        total_stock=serializers.IntegerField()
        in_stock=serializers.IntegerField()
        with_image=serializers.IntegerField()
        by_category=serializers.ListField(child=serializers.DictField())

    @action (detail=False, methods=["GET"],  url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        qs=self.get_queryset()
        stats=qs.aggregate(
            count=Count("*"),
            avg_price=Avg("price", default=0),
            max_price=Max("price", default=0),
            min_price=Min("price", default=0),
            total_stock=Sum("stock_quantity", default=0),
        )
        stats["in_stock"]=qs.filter(in_stock=True).count()
        stats["subscription"]=qs.filter(is_subscription=True).count()
        stats["with_image"] = qs.exclude(image__isnull=True).exclude(image="").count()
        stats["by_category"] = list(
            qs.values("category__name")
              .annotate(count=Count("id"))
              .order_by("-count")[:5]
        )

        serializer=self.StatsSerializer(instance=stats)

        return Response(serializer.data)


    @action(detail=True, methods=['post'], url_path='clear-image')
    def clear_image(self, request, pk=None):
        product = self.get_object()
        if product.image:
            product.image.delete(save=True) 
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(methods=['GET'], detail=False, url_path='generate-excel')
    def generate_excel(self, request, *args, **kwargs):
        wb = Workbook()
        ws = wb.active
        products = self.get_queryset().select_related('category')

        for p in products:
            ws.append([
                p.name,
                p.category.name if p.category else "",
                p.price,
            ])

        import io
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        response = FileResponse(
            buffer,
            as_attachment=True,
            filename=f"Выгрузка.xlsx"
        )
        return response


class PictureViewSet(mixins.CreateModelMixin,
                     mixins.DestroyModelMixin,
                     mixins.ListModelMixin,
                     mixins.RetrieveModelMixin,
                     GenericViewSet):
    queryset = Picture.objects.all()
    serializer_class = PictureSerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy', 'clear_image'):
            return [TotpRequired()]
        return super().get_permissions()


class OrderItemViewSet(OwnerFilterMixin,
                    mixins.CreateModelMixin, 
                    mixins.UpdateModelMixin, 
                    mixins.RetrieveModelMixin, 
                    mixins.DestroyModelMixin, 
                    mixins.ListModelMixin, 
                    GenericViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy', 'clear_image'):
            return [TotpRequired()]
        return super().get_permissions()

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        total_quantity = serializers.IntegerField()
        revenue = serializers.FloatField()
        avg_price = serializers.FloatField()
        products = serializers.IntegerField()
        orders = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        qs = self.get_queryset()

        stats = qs.aggregate(
            count=Count("*"),
            total_quantity=Sum("quantity", default=0),
            revenue=Sum(
                F("quantity") * F("price"),
                output_field=DecimalField(max_digits=14, decimal_places=2),
                default=0,
            ),
            avg_price=Avg("price", default=0),
        )
        stats["products"] = qs.values("product_id").count()
        stats["orders"] = qs.values("order_id").count()

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    def get_queryset(self):
        return super().get_queryset().exclude(order__status=Order.Status.CART)

class OrderViewSet(OwnerFilterMixin,
                    mixins.CreateModelMixin, 
                    mixins.UpdateModelMixin, 
                    mixins.RetrieveModelMixin, 
                    mixins.DestroyModelMixin, 
                    mixins.ListModelMixin, 
                    GenericViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy', 'clear_image'):
            return [TotpRequired()]
        return super().get_permissions()

    def get_queryset(self):
        return super().get_queryset().exclude(status=Order.Status.CART)

    @staticmethod
    def _get_cart(user):
        cart = Order.objects.filter(user=user, status=Order.Status.CART).first()
        if cart is None:
            cart = Order.objects.create(user=user, status=Order.Status.CART)
        return cart

    @staticmethod
    def _cart_response(cart):
        items = OrderItem.objects.filter(order=cart).select_related("product").order_by("id")
        data, total = [], Decimal("0")
        for item in items:
            line = item.price * item.quantity
            total += line
            data.append({
                "id": item.id,
                "product": item.product_id,
                "product_name": item.product.name if item.product else "",
                "quantity": item.quantity,
                "price": str(item.price),
                "line_total": str(line),
            })
        can_subscribe = bool(items)
        return Response({"id": cart.id, "items": data, "total": str(total), "can_subscribe": can_subscribe})

    @action(detail=False, methods=["GET"], url_path="cart", permission_classes=[IsAuthenticated])
    def get_cart_data(self, request, *args, **kwargs):
        return self._cart_response(self._get_cart(request.user))

    @action(detail=False, methods=["POST"], url_path="cart-add", permission_classes=[IsAuthenticated])
    def cart_add(self, request, *args, **kwargs):
        product = get_object_or_404(Product, id=request.data.get("product"))
        cart = self._get_cart(request.user)
        item = OrderItem.objects.filter(order=cart, product=product).first()
        if item:
            item.quantity += 1
            item.save()
        else:
            OrderItem.objects.create(order=cart, product=product, quantity=1,
                                     price=product.price, user=request.user)
        return self._cart_response(cart)

    @action(detail=False, methods=["POST"], url_path="cart-set", permission_classes=[IsAuthenticated])
    def cart_set(self, request, *args, **kwargs):
        cart = self._get_cart(request.user)
        item = get_object_or_404(OrderItem, id=request.data.get("item"), order=cart)
        try:
            quantity = int(request.data.get("quantity", 1))
        except (TypeError, ValueError):
            return Response({"detail": "Некорректное количество"}, status=400)
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save()
        return self._cart_response(cart)

    @action(detail=False, methods=["POST"], url_path="cart-remove", permission_classes=[IsAuthenticated])
    def cart_remove(self, request, *args, **kwargs):
        cart = self._get_cart(request.user)
        item = get_object_or_404(OrderItem, id=request.data.get("item"), order=cart)
        item.delete()
        return self._cart_response(cart)

    @action(detail=False, methods=["POST"], url_path="cart-checkout", permission_classes=[IsAuthenticated])
    def cart_checkout(self, request, *args, **kwargs):
        cart = self._get_cart(request.user)
        raw_date = request.data.get("delivery_date")
        delivery = parse_datetime(raw_date) if raw_date else None
        if delivery is None:
            return Response({"detail": "Укажите дату доставки"}, status=400)
        if timezone.is_naive(delivery):
            delivery = timezone.make_aware(delivery, timezone.get_current_timezone())

        items = list(OrderItem.objects.filter(order=cart).select_related("product"))
        if not items:
            return Response({"detail": "Корзина пуста"}, status=400)

        is_subscription = str(request.data.get("subscription", False)).lower() in ("true", "1")
        sub_period = None
        if is_subscription:
            try:
                sub_period = int(request.data.get("sub_period"))
            except (TypeError, ValueError):
                sub_period = 0
            
        total = Decimal("0")
        for item in items:
            item.price = item.product.price
            item.save(update_fields=["price"])
            total += item.price * item.quantity

        profile = getattr(request.user, "profile", None)
        start = delivery.date()
        cart.status = Order.Status.NEW
        cart.date_order = timezone.now()
        cart.delivery_date = delivery
        cart.delivery_address = request.data.get("delivery_address") or (profile.address if profile else "")
        cart.delivery_phone = request.data.get("delivery_phone") or (profile.phone if profile else "")
        cart.total_amount = total
        cart.subscription = is_subscription
        if is_subscription:
            cart.sub_period = sub_period
            cart.start_data = start
            cart.end_data = add_months(start, sub_period)
        cart.save()

        if is_subscription:
            SubscriptionLog.objects.create(order=cart, status=SubscriptionLog.Status.PENDING,
                                           date_order=timezone.now().date(), user=request.user)

        return Response({"id": cart.id})

    

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        total_amount = serializers.FloatField(source="total")
        avg_amount = serializers.FloatField()
        min_amount = serializers.FloatField()
        max_amount = serializers.FloatField()
        subscriptions = serializers.IntegerField()
        by_status = serializers.ListField(child=serializers.DictField())

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        qs = self.get_queryset()

        stats = qs.aggregate(
            count=Count("*"),
            total=Sum("total_amount", default=0),
            avg_amount=Avg("total_amount", default=0),
            min_amount=Min("total_amount", default=0),
            max_amount=Max("total_amount", default=0),
        )
        stats["subscriptions"] = qs.filter(subscription=True).count()
        stats["by_status"] = list(
            qs.values("status").annotate(count=Count("id")).order_by("-count")
        )

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class FlowerCategoryViewSet(mixins.CreateModelMixin, 
                    mixins.UpdateModelMixin, 
                    mixins.RetrieveModelMixin, 
                    mixins.DestroyModelMixin, 
                    mixins.ListModelMixin, 
                    GenericViewSet):
    queryset = FlowerCategory.objects.all()
    serializer_class = FlowerCategorySerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy', 'clear_image'):
            return [TotpRequired()]
        return super().get_permissions()


    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        with_image = serializers.IntegerField()
        by_season = serializers.ListField(child=serializers.DictField())

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        qs = self.get_queryset()

        stats = qs.aggregate(count=Count("*"))
        stats["with_image"] = qs.exclude(image__isnull=True).exclude(image="").count()
        stats["by_season"] = list(
            qs.values("season").annotate(count=Count("id")).order_by("-count")
        )

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class SubViewSet(OwnerFilterMixin,
                mixins.CreateModelMixin, 
                mixins.UpdateModelMixin, 
                mixins.RetrieveModelMixin, 
                mixins.DestroyModelMixin, 
                mixins.ListModelMixin, 
                GenericViewSet):
    queryset = SubscriptionLog.objects.all()
    serializer_class = SubscriptionLogSerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy', 'clear_image'):
            return [TotpRequired()]
        return super().get_permissions()


    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        by_status = serializers.ListField(child=serializers.DictField())
        first_date = serializers.DateField(allow_null=True)
        last_date = serializers.DateField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        qs = self.get_queryset()

        stats = qs.aggregate(
            count=Count("*"),
            first_date=Min("date_order"),
            last_date=Max("date_order"),
        )
        stats["by_status"] = list(
            qs.values("status").annotate(count=Count("id")).order_by("-count")
        )

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)
    
class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()
    @action(detail=False, url_path="register", methods=["POST"])
    def register(self, request, *args, **kwargs):
        username = request.data.get("username")
        password = request.data.get("password")
        if not username or not password:
            return Response({"success": False, "error": "Введите логин и пароль"}, status=400)
        if User.objects.filter(username=username).exists():
            return Response({"success": False, "error": "Такой логин уже занят"}, status=400)

        user = User.objects.create_user(
            username=username,
            password=password,
            email=request.data.get("email", ""),
            first_name=request.data.get("full_name", ""),
        )
        profile = user.profile
        profile.role = Profile.Role.customer
        profile.phone = request.data.get("phone", "")
        profile.address = request.data.get("address", "")
        profile.save()

        django_login(request, user)
        return Response({"success": True})

    @action(detail=False, url_path="refresh-totp", methods=['POST'])
    def refresh_totp(self, request, *args, **kwargs):
        if not self.request.user.is_authenticated:
            return Response({'detail': 'Authentication credentials were not provided.'}, status=403)

        random_str = pyotp.random_base32()
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()

        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        url = k.provisioning_uri(name=self.request.user.username, issuer_name="Цветочный магазин")
        return Response({
            "url": url
        })

    @action(detail=False, url_path="validate-totp", methods=["POST"])
    def validate_totp(self, request, *args, **kwargs):
        if not self.request.user.is_authenticated:
            return Response({'detail': 'Authentication credentials were not provided.'}, status=403)


        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()

        serializer = InnerSerializer(data=self.request.data)
        serializer.is_valid()

        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        if k.verify(serializer.validated_data['key']):
            request.session["totp_activated"] = True
            request.session['totp_timeout'] = (
                datetime.datetime.now() + datetime.timedelta(hours=1)
            ).timestamp()
            return Response({'status': 'ok'})

        request.session["totp_activated"] = False
        return Response({'status': 'resticted'})

    @action(detail=False, url_path="me", methods=['GET'])
    def get_me(self, request, *args, **kwargs):
        data = {
            'is_authenticated': self.request.user.is_authenticated,
        }

        if self.request.user.is_authenticated:
            profile = getattr(self.request.user, 'profile', None)
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "role": profile.role if profile else None,
                "phone": profile.phone if profile else None,
                "address": profile.address if profile else None,
                "is_superuser": self.request.user.is_superuser,
            })

        return Response(data=data)

    @action(detail=False, url_path="login", methods=['POST'])
    def login(self, *args, **kwargs):
        username = self.request.data.get('username')
        password = self.request.data.get('password')

        success = False
        status_code = 403
        
        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({
            'success': success
        }, status=status_code)

    @action(detail=False, url_path="logout", methods=['POST'])
    def logout(self, *args, **kwargs):
        django_logout(self.request)
        return Response()

    @action(detail=False, url_path="users", methods=['GET'])
    def get_users(self, request, *args, **kwargs):
        if not (request.user.is_superuser or request.user.profile.role == Profile.Role.manager):
            return Response([])
        users = User.objects.values('id', 'username', 'first_name', 'last_name')
        return Response(list(users))

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        with_phone = serializers.IntegerField()
        with_address = serializers.IntegerField()
        by_role = serializers.ListField(child=serializers.DictField())

    @action(detail=False, url_path="stats", methods=['GET'])
    def get_stats(self, request, *args, **kwargs):
        qs = Profile.objects.all()

        stats = qs.aggregate(count=Count("*"))
        stats["with_phone"] = qs.exclude(phone="").count()
        stats["with_address"] = qs.exclude(address="").count()
        stats["by_role"] = [
            {
                "role": ROLE_NAMES.get(row["role"], str(row["role"])),
                "count": row["count"],
            }
            for row in qs.values("role").annotate(count=Count("id")).order_by("-count")
        ]

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)