from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Count, Sum, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .forms import Search, PlantForm, MatchForm, AskForm, ReplyForm
from .models import Listing, Preference, Saved, Inquiry
from .services import available, catalog, PriceIndex, Matcher


def page(request, items):
    return Paginator(items, 12).get_page(request.GET.get("page"))


def home(request):
    form = Search(request.GET)
    rows = []
    if form.is_valid():
        rows = catalog(form.cleaned_data)
        if form.cleaned_data["order"] == "deal":
            rows = PriceIndex().deals(rows)
    results = page(request, rows)
    if results and form.cleaned_data["order"] != "deal":
        index = PriceIndex()
        results.object_list = [index.annotate(p) for p in results]
    stats = available().aggregate(
        total=Count("pk"),
        owners=Count("seller", distinct=True),
        kinds=Count("species", distinct=True),
    )
    return render(request, "home.html", dict(form=form, items=results, stats=stats))


def match(request):
    user = request.user
    pref = (
        Preference.objects.filter(user=user).first() if user.is_authenticated else None
    )
    form = MatchForm(request.POST if request.method == "POST" else None, instance=pref)
    items = None
    if form.is_valid():
        pref = form.save(commit=False)
        if user.is_authenticated:
            pref.user = user
            pref.save()
        items = Matcher(pref).rank()
    return render(request, "match.html", dict(form=form, items=items))


def detail(request, pk):
    p = get_object_or_404(available(), pk=pk)
    PriceIndex().annotate(p)
    form = AskForm(request.POST if request.method == "POST" else None)
    saved = []
    asked = False
    if request.user.is_authenticated:
        saved = Saved.objects.filter(user=request.user, listing=p).values_list(
            "kind", flat=True
        )
        asked = Inquiry.objects.filter(buyer=request.user, listing=p).exists()
        if p.seller != request.user and p.seller.is_active and form.is_valid():
            Inquiry.objects.get_or_create(
                buyer=request.user, listing=p, defaults=form.cleaned_data
            )
            return redirect("account")
    return render(
        request, "detail.html", dict(p=p, form=form, saved=saved, asked=asked)
    )


def signup(request):
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "form.html", dict(form=form, title="Регистрация"))


@login_required
def edit(request, pk=None):
    item = (
        get_object_or_404(Listing, pk=pk, seller=request.user, active=True)
        if pk
        else None
    )
    form = PlantForm(
        request.POST if request.method == "POST" else None, request.FILES, instance=item
    )
    if form.is_valid():
        listing = form.save(commit=False)
        listing.seller = request.user
        listing.save()
        messages.success(request, "Объявление сохранено")
        return redirect("detail", pk=listing.pk)
    return render(
        request,
        "form.html",
        dict(form=form, title="Изменить объявление" if item else "Новое объявление"),
    )


@login_required
@require_POST
def archive(request, pk):
    item = get_object_or_404(Listing, seller=request.user, pk=pk)
    item.active = False
    item.save(update_fields=["active"])
    return redirect("account")


@login_required
@require_POST
def toggle(request, pk, kind):
    if kind not in ("fav", "cart"):
        return redirect("home")
    listing = get_object_or_404(available(), pk=pk)
    entry, created = Saved.objects.get_or_create(
        listing=listing, user=request.user, kind=kind
    )
    if not created:
        entry.delete()
    return redirect("detail", pk=pk)


@login_required
def account(request):
    items = (
        Listing.objects.filter(seller=request.user)
        .select_related("species")
        .order_by("-created")
    )
    saved = available()
    cart = saved.filter(saved__user=request.user, saved__kind="cart")
    inquiries = (
        Inquiry.objects.filter(Q(buyer=request.user) | Q(listing__seller=request.user))
        .select_related("buyer", "listing__seller")
        .order_by("-created")
    )
    return render(
        request,
        "account.html",
        dict(
            items=items,
            cart=cart,
            total=cart.aggregate(total=Sum("price"))["total"] or 0,
            favorites=saved.filter(saved__user=request.user, saved__kind="fav"),
            inquiries=inquiries,
            
        ),
    )


@login_required
@require_POST
def reply(request, pk):
    inquiry = get_object_or_404(Inquiry, pk=pk, listing__seller=request.user)
    form = ReplyForm(request.POST, instance=inquiry)
    if form.is_valid():
        form.save()
    else:
        messages.error(request, "Введите ответ длиной до 800 символов.")
    return redirect("account")

