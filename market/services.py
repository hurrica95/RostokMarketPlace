import pandas as pd
from .models import Listing


def available():
    return Listing.objects.filter(active=True).select_related(
        "species__category", "seller"
    )


def catalog(data):
    items = available()
    # SQLite не выполняет регистронезависимый поиск по кириллице.
    for field in ("category", "stage"):
        if data.get(field):
            items = items.filter(
                **{f"species__{field}" if field == "category" else field: data[field]}
            )
    if data.get("price"):
        items = items.filter(price__lte=data["price"])
    if data.get("delivery"):
        items = items.filter(delivery__in=["both", data["delivery"]])
    if data.get("q") or data.get("city"):
        q = data["q"].casefold()
        city = data["city"].casefold()
        ids = [
            p.pk
            for p in items
            if city in p.city.casefold()
            and q in f"{p.title} {p.species.name} {p.seller.username}".casefold()
        ]
        items = items.filter(pk__in=ids)
    order = data.get("order")
    return items.order_by(order if order in ("price", "-price") else "-created", "pk")


class PriceIndex:
    def __init__(self):
        self.groups = {}
        values = available().values("id", "species_id", "stage", "price")
        table = pd.DataFrame.from_records(list(values))
        if not table.empty:
            for key, group in table.groupby(["species_id", "stage"]):
                self.groups[key] = group.set_index("id")["price"]

    def annotate(self, item):
        prices = self.groups.get((item.species_id, item.stage))
        item.analysis = None
        if prices is None:
            return item
        peers = prices.drop(item.pk, errors="ignore")
        if len(peers) < 3:
            return item
        low, median, high = peers.quantile([0.25, 0.5, 0.75]).tolist()
        discount = round((median - item.price) * 100 / median, 1)
        scale = max(item.price, peers.max())
        item.analysis = dict(
            count=len(peers),
            low=low,
            median=median,
            high=high,
            discount=discount,
            delta=round(abs(discount), 1),
            bars=[
                (label, value, round(100 * value / scale))
                for label, value in [
                    ("Нижний квартиль", low),
                    ("Медиана", median),
                    ("Верхний квартиль", high),
                    ("Эта цена", item.price),
                ]
            ],
        )
        return item

    def deals(self, items):
        rows = [self.annotate(p) for p in items]
        return sorted(
            [p for p in rows if p.analysis and p.analysis["discount"] > 0],
            key=lambda p: -p.analysis["discount"],
        )


class Matcher:
    def __init__(self, preferences):
        self.p = preferences

    def score(self, item):
        species = item.species
        parts = [
            ("Свет", 40 - 20 * abs(self.p.light - species.light), 40),
            ("Полив", 40 - 20 * abs(self.p.water - species.water), 40),
            ("Опыт", 20 - 10 * max(0, species.level - self.p.level), 20),
        ]
        item.score = sum(part[1] for part in parts)
        item.reason = " · ".join(
            f"{name} {score}/{limit}" for name, score, limit in parts
        )
        return item

    def rank(self):
        items = available().filter(price__lte=self.p.budget)
        if self.p.pets:
            items = items.filter(species__pet_ok=True)
        index = PriceIndex()
        return sorted(
            (index.annotate(self.score(item)) for item in items),
            key=lambda p: (-p.score, p.price, p.pk),
        )
