from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

# Create your models here.
class Profile(models.Model):
    class Role(models.IntegerChoices):
        undefined = 0
        manager = 1
        customer = 2

    user = models.OneToOneField("auth.User", on_delete=models.CASCADE, null=True, blank=True)
    role = models.IntegerField("Роль", choices=Role, default=Role.undefined)
    phone = models.TextField("Телефон", blank=True, default="")
    address = models.TextField("Адрес", blank=True, default="")
    totp_key = models.TextField("TOTP ключ", null=True, blank=True)

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"

    def __str__(self):
        return self.user.username if self.user else f"Profile {self.id}"


@receiver(post_save, sender=User)
def on_user_create(sender, instance, created, *args, **kwargs):
    if created:
        Profile.objects.create(user=instance, role=Profile.Role.undefined)

   
##class Customer(models.Model):
    ##full_name=models.TextField("ФИО")
    ##email=models.EmailField("Email")
    ##phone=models.TextField("Номер телефона")
    ##address=models.TextField("Адрес")
    ##user=models.ForeignKey("auth.User", verbose_name="Пользователь", on_delete=models.CASCADE, null=True)

    ##class Meta:
        ##verbose_name="Клиент"
        ##verbose_name_plural="Клиенты"

class Order(models.Model):
    user=models.ForeignKey("auth.user", verbose_name="Пользователь", on_delete=models.CASCADE, null=True)
    date_order=models.DateTimeField("Дата заказа")
    delivery_date=models.DateTimeField("Дата доставки")
    status=models.TextField("Статус заказа")
    total_amount=models.DecimalField("Итоговая стоимость", max_digits=10, decimal_places=2)
    subscription=models.BooleanField("Подписка")
    sub_period=models.IntegerField("Период подписки")
    start_data=models.DateField("Дата начала подпсики")
    end_data=models.DateField("Дата окончания подписки")
    auto_renew=models.BooleanField("Автопродление")
    delivery_address = models.TextField("Адрес доставки", blank=True, default="")
    delivery_phone = models.TextField("Телефон получателя", blank=True, default="")

    class Meta:
        verbose_name="Заказ"
        verbose_name_plural="Заказы"

    def __str__(self) -> str:
        return f"Заказ №{self.pk}"


class SubscriptionLog(models.Model):
    order=models.ForeignKey("Order", on_delete=models.CASCADE, null=True)
    status=models.TextField("Статус падписки")
    date_order=models.DateField("Дата заказа")
    user=models.ForeignKey("auth.User", verbose_name="Пользователь", on_delete=models.CASCADE, null=True)

    class Meta:
        verbose_name="Лог подписки"
        verbose_name_plural="Логи подписки"

class OrderItem(models.Model):
    order=models.ForeignKey("Order", on_delete=models.CASCADE, null=True)
    product=models.ForeignKey("Product", on_delete=models.CASCADE, null=True)
    quantity=models.IntegerField("Количество")
    price=models.DecimalField("Цена", max_digits=10, decimal_places=2)
    user = models.ForeignKey("auth.User", on_delete=models.CASCADE, null=True, verbose_name="Пользователь")
    
    class Meta:
        verbose_name="Состав заказа"
        verbose_name_plural="Состав заказов"

    def __str__(self) -> str:
        return f"Позиция #{self.pk}"

class Product(models.Model):
    name=models.TextField("Название")
    category=models.ForeignKey("FlowerCategory", on_delete=models.CASCADE, null=True)
    price=models.DecimalField("Цена", max_digits=10, decimal_places=2)
    description=models.TextField("Описание")
    image=models.ImageField("Фото", null=True, blank=True, upload_to='product')
    images=models.ManyToManyField("Picture", related_name="product_images", blank=True)
    #image=models.ForeignKey("ProductPhoto", on_delete=models.CASCADE, null=True)
    #images=models.ManyToManyField("ProductPhoto", related_name="product_images", blank=True)
    in_stock=models.BooleanField("Наличие")
    stock_quantity=models.IntegerField("Количество")
    is_subscription=models.BooleanField("Подписка")

    class Meta:
        verbose_name="Товар"
        verbose_name_plural="Товары"

    def __str__(self) -> str:
        return self.name

class Picture(models.Model):
    image = models.ImageField(upload_to="product_photos")
    class Meta:
        verbose_name = "Фото"
        verbose_name_plural = "Фотографии"

    def __str__(self):
        return f"Фото {self.id}"


# class ProductPhoto(models.Model):
#     product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="photos", verbose_name="Товар")
#     image = models.ImageField("Фото", upload_to="product_photos", null=True, blank=True)

#     class Meta:
#         verbose_name = "Фото товара"
#         verbose_name_plural = "Фото товаров"

#     def __str__(self):
#             return f"Фото {self.id} — {self.product.name}"
    
    
class FlowerCategory(models.Model):
    name=models.TextField("Название")
    description=models.TextField("Описание")
    season=models.TextField("Сезон")
    image=models.ImageField("Фото", null=True, upload_to='category')

    class Meta:
        verbose_name="Категория цветов"
        verbose_name_plural="Категории цветов"

    def __str__(self) -> str:
            return self.name


