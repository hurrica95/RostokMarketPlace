import json
from django.conf import settings
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction
from market.models import Category, Species, Listing


class Command(BaseCommand):
    help = "Импорт учебных карточек из исходного прототипа"

    @transaction.atomic
    def handle(self, **kwargs):
        rows = json.loads(
            (settings.BASE_DIR / "data/plants.json").read_text(encoding="utf8")
        )
        sellers = []
        for i in range(5):
            user, created = User.objects.get_or_create(
                username=f"collector_{i+1}", defaults={"is_active": False}
            )
            if created:
                user.set_unusable_password()
                user.save()
            elif user.is_active:
                raise ValueError("Имя учебного продавца занято")
            sellers.append(user)
        count = 0
        for n, row in enumerate(rows):
            category, _ = Category.objects.get_or_create(
                code=row["code"], defaults={"name": row["category"]}
            )
            light, water, level = row["care"]
            species, _ = Species.objects.get_or_create(
                name=row["name"],
                defaults=dict(
                    category=category,
                    light=light,
                    water=water,
                    level=level,
                    pet_ok=row["pet"],
                ),
            )
            for j, factor in enumerate([100, 85, 110, 125, 94]):
                item, created = Listing.objects.get_or_create(
                    source=f"prototype-{n}-{j}",
                    defaults=dict(
                        seller=sellers[j],
                        species=species,
                        title=row["title"],
                        city=row["city"],
                        stage=row["stage"],
                        description=row["description"],
                        price=round(row["price"] * factor / 100),
                        delivery=["both", "pickup", "ship"][j % 3],
                    ),
                )
                if created:
                    item.full_clean()
                count += created
        self.stdout.write(f"Добавлено: {count}")
