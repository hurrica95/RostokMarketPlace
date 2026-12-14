from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

LIGHT = [(1, "Полутень"), (2, "Рассеянный свет"), (3, "Яркое солнце")]
WATER = [(1, "Редко"), (2, "Умеренно"), (3, "Часто")]
LEVEL = [(1, "Начинающий"), (2, "Любитель"), (3, "Опытный")]
STAGES = [(x, x) for x in ("Укоренено", "Черенок", "Семена", "Взрослое")]
DELIVERY = [("pickup", "Самовывоз"), ("ship", "Отправка"), ("both", "Оба способа")]
LIMITS = [MinValueValidator(1), MaxValueValidator(10000000)]


class Category(models.Model):
    name = models.CharField("Название", max_length=60, unique=True)
    code = models.SlugField(unique=True)

    def __str__(self):
        return self.name


class Care(models.Model):
    light = models.IntegerField("Освещение", choices=LIGHT)
    water = models.IntegerField("Полив", choices=WATER)
    level = models.IntegerField("Опыт", choices=LEVEL)

    class Meta:
        abstract = True


class Species(Care):
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    name = models.CharField("Сорт", max_length=110, unique=True)
    pet_ok = models.BooleanField("Отметка для домов с питомцами", default=False)

    def __str__(self):
        return self.name


class Preference(Care):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    budget = models.PositiveIntegerField("Бюджет, ₽", validators=LIMITS, default=3000)
    pets = models.BooleanField("Только с отметкой для питомцев", default=False)

    def __str__(self):
        return self.user.username


class Listing(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE)
    species = models.ForeignKey(Species, on_delete=models.PROTECT, verbose_name="Сорт")
    title = models.CharField("Заголовок", max_length=130)
    city = models.CharField("Город", max_length=70)
    stage = models.CharField("Форма продажи", choices=STAGES, max_length=24)
    delivery = models.CharField("Передача", choices=DELIVERY, max_length=12)
    price = models.PositiveIntegerField("Цена, ₽", validators=LIMITS)
    photo = models.ImageField(
        "Фото JPEG или PNG до 5 МБ", upload_to="plants/", blank=True
    )
    description = models.TextField("Описание", max_length=2000)
    active = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)
    source = models.CharField(max_length=60, unique=True, null=True, editable=False)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gt=0), name="positive_price"
            )
        ]

    def __str__(self):
        return self.title


class Saved(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    kind = models.CharField(
        max_length=12, choices=[("fav", "Избранное"), ("cart", "Корзина")]
    )

    class Meta:
        unique_together = ("user", "listing", "kind")


class Inquiry(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    buyer = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField("Сообщение продавцу", max_length=800)
    reply = models.TextField("Ответ", max_length=800, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("buyer", "listing")
