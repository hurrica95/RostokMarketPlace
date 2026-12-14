from io import BytesIO
from uuid import uuid4
from PIL import Image, ImageOps
from django import forms
from django.core.files.base import ContentFile
from .models import Listing, Category, Preference, Inquiry, STAGES


class Search(forms.Form):
    q = forms.CharField(label="Растение или продавец", max_length=100, required=False)
    category = forms.ModelChoiceField(
        Category.objects.all(),
        label="Категория",
        empty_label="Все категории",
        required=False,
    )
    city = forms.CharField(label="Город", max_length=70, required=False)
    stage = forms.ChoiceField(
        label="Форма", choices=[("", "Любая")] + STAGES, required=False
    )
    delivery = forms.ChoiceField(
        label="Передача",
        choices=[("", "Любая"), ("pickup", "Самовывоз"), ("ship", "Отправка")],
        required=False,
    )
    price = forms.IntegerField(
        label="До, ₽", min_value=1, max_value=10000000, required=False
    )
    order = forms.ChoiceField(
        label="Сначала",
        choices=[
            ("", "Новые"),
            ("price", "Дешевле"),
            ("-price", "Дороже"),
            ("deal", "Ниже медианы"),
        ],
        required=False,
    )


class PlantForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = [
            "species",
            "title",
            "stage",
            "price",
            "city",
            "delivery",
            "photo",
            "description",
        ]

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if not photo or "photo" not in self.files:
            return photo
        if (
            photo.size > 5 * 1024**2
            or photo.image.format not in ("JPEG", "PNG")
            or photo.image.width * photo.image.height > 16000000
        ):
            raise forms.ValidationError("Нужен JPEG или PNG до 5 МБ и 16 Мп.")
        try:
            image = ImageOps.exif_transpose(Image.open(photo)).convert("RGB")
            image.thumbnail((1400, 1400))
            output = BytesIO()
            image.save(output, "JPEG", quality=87)
            return ContentFile(output.getvalue(), name=uuid4().hex + ".jpg")
        except (ValueError, OSError) as exc:
            raise forms.ValidationError("Файл повреждён.") from exc


class MatchForm(forms.ModelForm):
    class Meta:
        model = Preference
        fields = ["light", "water", "level", "budget", "pets"]


class AskForm(forms.ModelForm):
    class Meta:
        model = Inquiry
        fields = ["message"]


class ReplyForm(forms.ModelForm):
    class Meta:
        model = Inquiry
        fields = ["reply"]

    reply = forms.CharField(label="Ответ", max_length=800, widget=forms.Textarea)
