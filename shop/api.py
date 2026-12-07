from rest_framework import viewsets
from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins
from rest_framework.response import Response
from rest_framework.decorators import action

from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate

from shop.models import Product, ProductPhoto, OrderItem, Order, SubscriptionLog, FlowerCategory
from shop.serializers import ProductSerializer, ProductPhotoSerializer, OrderItemSerializer, OrderSerializer, SubscriptionLogSerializer, FlowerCategorySerializer

class OwnerFilterMixin:
    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user

        if not user.is_authenticated:
            return qs.none()

        if user.is_superuser:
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
    queryset = Product.objects.all().prefetch_related("photos")
    serializer_class = ProductSerializer


class ProductPhotoViewSet(viewsets.ModelViewSet):
    queryset = ProductPhoto.objects.all()
    serializer_class = ProductPhotoSerializer

class OrderItemViewSet(OwnerFilterMixin,
                    mixins.CreateModelMixin, 
                    mixins.UpdateModelMixin, 
                    mixins.RetrieveModelMixin, 
                    mixins.DestroyModelMixin, 
                    mixins.ListModelMixin, 
                    GenericViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer

class OrderViewSet(OwnerFilterMixin,
                    mixins.CreateModelMixin, 
                    mixins.UpdateModelMixin, 
                    mixins.RetrieveModelMixin, 
                    mixins.DestroyModelMixin, 
                    mixins.ListModelMixin, 
                    GenericViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

class FlowerCategoryViewSet(mixins.CreateModelMixin, 
                    mixins.UpdateModelMixin, 
                    mixins.RetrieveModelMixin, 
                    mixins.DestroyModelMixin, 
                    mixins.ListModelMixin, 
                    GenericViewSet):
    queryset = FlowerCategory.objects.all()
    serializer_class = FlowerCategorySerializer

# class CustomerViewSet(OwnerFilterMixin,
#                     mixins.CreateModelMixin, 
#                     mixins.UpdateModelMixin, 
#                     mixins.RetrieveModelMixin, 
#                     mixins.DestroyModelMixin, 
#                     mixins.ListModelMixin, 
#                     GenericViewSet):
#     queryset = Customer.objects.all()
#     serializer_class = CustomerSerializer

#     @action(detail=False, methods=['GET'], url_path='my')
#     def get_my(self, *args, **kwargs):
#         if not self.request.user.is_authenticated:
#             return Response([])
#         customers = Customer.objects.filter(user=self.request.user)
#         serializer = CustomerSerializer(customers, many=True)
#         return Response(serializer.data)

class SubViewSet(OwnerFilterMixin,
                mixins.CreateModelMixin, 
                mixins.UpdateModelMixin, 
                mixins.RetrieveModelMixin, 
                mixins.DestroyModelMixin, 
                mixins.ListModelMixin, 
                GenericViewSet):
    queryset = SubscriptionLog.objects.all()
    serializer_class = SubscriptionLogSerializer
    
class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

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
        if not request.user.is_superuser:
            return Response([])
        users = User.objects.values('id', 'username', 'first_name', 'last_name')
        return Response(list(users))