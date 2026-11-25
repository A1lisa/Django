from rest_framework import viewsets
from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins

from shop.models import Product, ProductPhoto, OrderItem, Order, Customer, SubscriptionLog, FlowerCategory
from shop.serializers import ProductSerializer, ProductPhotoSerializer, OrderItemSerializer, OrderSerializer, CustomerSerializer, SubscriptionLogSerializer, FlowerCategorySerializer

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

class OrderItemViewSet(mixins.CreateModelMixin, 
                    mixins.UpdateModelMixin, 
                    mixins.RetrieveModelMixin, 
                    mixins.DestroyModelMixin, 
                    mixins.ListModelMixin, 
                    GenericViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer

class OrderViewSet(mixins.CreateModelMixin, 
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

class CustomerViewSet(mixins.CreateModelMixin, 
                    mixins.UpdateModelMixin, 
                    mixins.RetrieveModelMixin, 
                    mixins.DestroyModelMixin, 
                    mixins.ListModelMixin, 
                    GenericViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

    def get_queryset(self):
        qs = super().get_queryset()        
        qs = qs.filter(user=self.request.user)
        return qs

class SubViewSet(mixins.CreateModelMixin, 
                    mixins.UpdateModelMixin, 
                    mixins.RetrieveModelMixin, 
                    mixins.DestroyModelMixin, 
                    mixins.ListModelMixin, 
                    GenericViewSet):
    queryset = SubscriptionLog.objects.all()
    serializer_class = SubscriptionLogSerializer
    
    