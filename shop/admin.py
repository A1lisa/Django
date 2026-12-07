from django.contrib import admin

from shop.models import Profile, Order, FlowerCategory, Product, ProductPhoto, SubscriptionLog, OrderItem
admin.site.register(ProductPhoto)
# Register your models here.
# @admin.register(Customer)
# class CustomerAdmin(admin.ModelAdmin):
#     list_display=['id', 'full_name', 'email', 'phone', 'address' ]

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "role", "phone", "address")

    def has_add_permission(self, request):
        return False
    
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
     list_display=['id', 'user', 'date_order', 'delivery_date', 'status', 'total_amount', 'subscription', 'sub_period', 'start_data', 'end_data', 'auto_renew', 'delivery_address', 'delivery_phone']    

  
@admin.register(FlowerCategory)
class FlowerCategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "season")

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "category", "price", "in_stock", "stock_quantity", "is_subscription")


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "product", "quantity", "price")


@admin.register(SubscriptionLog)
class SubscriptionLogAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "status", "date_order")
