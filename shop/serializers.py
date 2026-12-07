from rest_framework import serializers
from shop.models import Product, ProductPhoto, OrderItem, Order, FlowerCategory, SubscriptionLog


def check_owner(serializer, obj):
    request = serializer.context.get('request')
    if obj is None or request is None or request.user.is_superuser:
        return obj
    if not request.user.is_authenticated or obj.user != request.user:
        raise serializers.ValidationError("Эта запись принадлежит другому пользователю")
    return obj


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


# class CustomerSerializer(serializers.ModelSerializer):
#     def create(self, validated_data):
#         if 'request' in self.context and self.context['request'].user.is_authenticated:
#             validated_data['user'] = self.context['request'].user

#         return super().create(validated_data)

#     class Meta:
#             model = Customer
#             fields = ['id', 'full_name', 'email', 'phone', 'address', 'user']

class OrderSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        if 'request' in self.context and self.context['request'].user.is_authenticated:
            validated_data['user'] = self.context['request'].user

            profile = getattr(self.context['request'].user, 'profile', None)
            if profile and not validated_data.get('delivery_address'):
                validated_data['delivery_address'] = profile.address
            if profile and not validated_data.get('delivery_phone'):
                validated_data['delivery_phone'] = profile.phone

        return super().create(validated_data)
    
    class Meta:
            model = Order
            fields = "__all__"
            read_only_fields = ("user",)

class OrderItemSerializer(serializers.ModelSerializer):
    # order=OrderSerializer(read_only=True)
     #product=ProductSerializer(read_only=True)
    def create(self, validated_data):
            if 'request' in self.context and self.context['request'].user.is_authenticated:
                validated_data['user'] = self.context['request'].user

            return super().create(validated_data)
    
    def validate_order(self, value):
        return check_owner(self, value)
    
    class Meta:
          model=OrderItem
          fields="__all__"
          read_only_fields = ("user",)

class SubscriptionLogSerializer(serializers.ModelSerializer):
     #order=OrderSerializer(read_only=True)
    def create(self, validated_data):
        if 'request' in self.context and self.context['request'].user.is_authenticated:
            validated_data['user'] = self.context['request'].user
     
        return super().create(validated_data)

    def validate_order(self, value):
        return check_owner(self, value)
    
    class Meta:
          model=SubscriptionLog
          fields="__all__"
          read_only_fields = ("user",)
