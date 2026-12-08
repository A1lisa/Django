import datetime
import random
import re

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from faker import Faker
from tqdm import tqdm
from transliterate import translit

from shop.models import (
    FlowerCategory,
    Order,
    OrderItem,
    Product,
    ProductPhoto,
    Profile,
    SubscriptionLog,
)
SEASONS=["весна", "лето", "осень", "зима", "круглый год"]
ORDER_STATUSES = ["Новый", "В работе", "Доставлен", "Отменён"]
SUB_STATUSES = ["Активна", "Приостановлена", "Завершена"]

class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker('ru_RU')

        for i in tqdm(range(1000)):
            fio = fake.name()

            fio_translited = translit(fio, 'ru', reversed=True).lower()
            fio_translited = re.sub("['-]", "", fio_translited)
            fio_translited = fio_translited.replace(" ", "_")

            username = f"customer_{fio_translited}_{i}"

            splitted_name = fio.split(" ")

            if len(splitted_name) != 3:
                fio = fake.last_name() + " " + fake.first_name() + " " + fake.middle_name()
                splitted_name = fio.split(" ")

            first_name, last_name, _ = splitted_name

            user = User.objects.create_user(
                username=username,
                email=f"{username}@yandex.ru",
                first_name=first_name,
                last_name=last_name,
                password="123"
            )

            user.profile.role = Profile.Role.customer
            user.profile.phone = fake.phone_number()[:20]
            user.profile.address = fake.address().replace("\n", ", ")
            user.profile.save()

        users = list(User.objects.filter(profile__role=Profile.Role.customer))

        categories = []
        for _ in tqdm(range(1000)):
            categories.append(FlowerCategory.objects.create(
                name=fake.word(),
                description=fake.sentence(nb_words=12),
                season=random.choice(SEASONS)
            ))

        products = []
        for _ in tqdm(range(1000)):
            products.append(Product.objects.create(
                name=fake.word(),
                category=random.choice(categories),
                price=random.randint(500, 150000),
                description=fake.sentence(nb_words=10),
                in_stock=random.choice([True, False]),
                stock_quantity=random.randint(0, 150),
                is_subscription=random.choice([True, False])
            ))

        for _ in tqdm(range(1000)):
            ProductPhoto.objects.create(
                product=random.choice(products)
            )

        orders = []
        for _ in tqdm(range(1000)):
            orders.append(Order.objects.create(
                user=random.choice(users),
                date_order=fake.date_time_between(
                    start_date="-1y",
                    end_date="now",
                    tzinfo=datetime.timezone.utc
                ),
                delivery_date=fake.date_time_between(
                    start_date="now",
                    end_date="+1w",
                    tzinfo=datetime.timezone.utc
                ),
                status=random.choice(ORDER_STATUSES),
                total_amount=random.randint(1000, 50000),
                subscription=random.choice([True, False]),
                sub_period=random.randint(1,12),
                start_data=fake.date_between(start_date="-1y", end_date="today"),
                end_data=fake.date_between(start_date="today", end_date="+1y"),
                auto_renew=random.choice([True, False]),
                delivery_address=fake.address().replace("\n", ", "),
                delivery_phone=fake.phone_number()[:20]
            ))

        for _ in tqdm(range(1000)):
            order = random.choice(orders)
            product = random.choice(products)

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=random.randint(1, 5),
                price=product.price,
                user=order.user
            )

        for _ in tqdm(range(1000)):
            order = random.choice(orders)

            SubscriptionLog.objects.create(
                order=order,
                status=random.choice(SUB_STATUSES),
                date_order=order.date_order.date(),
                user=order.user
            )