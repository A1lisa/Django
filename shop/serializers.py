from rest_framework import serializers
from shop.models import Product, ProductPhoto, Customer, OrderItem, Order, FlowerCategory, SubscriptionLog

class FlowerCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FlowerCategory
        fields = "__all__"

class ProductPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductPhoto
        fields = ['id', 'product', 'image']

class ProductSerializer(serializers.ModelSerializer):
    #category = FlowerCategorySerializer()#(read_only=True)
    photos = ProductPhotoSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = ['id', 'name', 'category', 'price', 'description', 'image', 'in_stock', 'stock_quantity', 'is_subscription', "photos",]


class CustomerSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        if 'request' in self.context:
            validated_data['user'] = self.context['request'].user

        return super().create(validated_data)

    class Meta:
            model = Customer
            fields = ['id', 'full_name', 'email', 'phone', 'address', 'user']

class OrderSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        if 'request' in self.context and self.context['request'].user.is_authenticated:
            validated_data['user'] = self.context['request'].user

        return super().create(validated_data)
    
    class Meta:
            model = Order
            fields = "__all__"

class OrderItemSerializer(serializers.ModelSerializer):
    # order=OrderSerializer(read_only=True)
     #product=ProductSerializer(read_only=True)

     class Meta:
          model=OrderItem
          fields="__all__"
class SubscriptionLogSerializer(serializers.ModelSerializer):
     #order=OrderSerializer(read_only=True)

     class Meta:
          model=SubscriptionLog
          fields="__all__"

