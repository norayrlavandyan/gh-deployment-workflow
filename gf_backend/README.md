# Grigoryans Flowers — Django backend

Django backend grigoryansflowers.html կայքի համար։ Ունի.
- **Django admin** (`/admin/`) — ադմին հարթակ ապրանքների և պատվերների կառավարման համար (built-in, անվճար, անվտանգ)
- **REST API** (`/api/products/`, `/api/orders/`) — frontend-ի համար

## 1. Տեղադրում (մեկ անգամ)

```bash
python -m venv venv
source venv/bin/activate        # Windows-ում՝ venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # խմբագրեք .env-ը, հատկապես DJANGO_SECRET_KEY

python manage.py migrate
python manage.py createsuperuser   # ադմինի մուտքի համար (անուն + գաղտնաբառ)
python manage.py seed_products     # ավելացնում է 8 օրինակելի ապրանք (կամընտիր)
```

## 2. Գործարկում (ամեն անգամ՝ զարգացման ժամանակ)

```bash
source venv/bin/activate
python manage.py runserver
```

Հիմա՝
- Ադմին հարթակ՝ **http://127.0.0.1:8000/admin/**
- API՝ **http://127.0.0.1:8000/api/products/** և **http://127.0.0.1:8000/api/orders/**

## 3. Ադմին հարթակ

Սա Django-ի ներկառուցված admin-ն է (ոչ թե HTML artifact-ի դեմո-ադմինը)՝ արդեն ունի.
- Մուտք օգտանունով/գաղտնաբառով (անվտանգ, ոչ թե `admin123` կոշտ կոդավորված)
- Ապրանքների ցանկ, ավելացում, խմբագրում, ջնջում, նկարի վերբեռնում, առկայության նշում
- Պատվերների ցանկ, զտում ըստ կարգավիճակի/ամսաթվի, որոնում, կարգավիճակի արագ փոփոխում, ներքին տողերի դիտում

Ցանկության դեպքում հետագայում կարող ենք Django admin-ի տեսքը մոտեցնել ձեր HTML artifact-ի ադմին դիզայնին (logo, գույներ)։

## 4. REST API համառոտ

| Մեթոդ | URL | Նկարագրություն |
|---|---|---|
| GET | `/api/products/` | Ապրանքների ցանկ (միայն in_stock). պարամետրեր՝ `category`, `occasion`, `max_price`, `q` |
| GET | `/api/products/<id>/` | Մեկ ապրանք |
| POST | `/api/orders/` | Պատվերի ստեղծում (տես below) |
| GET | `/api/orders/` | Պատվերների ցանկ (production-ում սահմանափակեք, տես §6) |
| PATCH | `/api/orders/<id>/` | Կարգավիճակի փոփոխում |

**POST /api/orders/ օրինակ՝**
```json
{
  "items": [{"id": 1, "qty": 2}, {"id": 3, "qty": 1}],
  "receiver_name": "Անի",
  "receiver_phone": "+37477000000",
  "sender_phone": "+37499000000",
  "address": "Երևան, Աբովյան 10",
  "delivery_date": "2026-10-15",
  "delivery_slot": "12:00–15:00",
  "card_text": "Շնորհավոր ծնունդ",
  "payment_method": "Կանխիկ՝ առաքման ժամանակ"
}
```
Պատասխանում՝ ամբողջական պատվերը, գումարներով (subtotal/delivery_fee/total հաշվարկվում են սերվերում, ոչ frontend-ում)։

## 5. `/`-ի դեպքում կայքի ցուցադրում

Frontend-ը (`grigoryansflowers.html`) արդեն դրված է `shop/templates/shop/index.html`-ում և սպասարկվում է ուղղակիորեն Django-ից՝ `config/urls.py`-ում ավելացված տողով.

```python
path("", FrontendView.as_view(), name="frontend"),
```

Այսպիսով՝ **http://127.0.0.1:8000/** բացում է հենց կայքը, իսկ `API`-ի հասցեն frontend-ում արդեն փոխված է հարաբերական ուղու՝ `const API = "/api";`, քանի որ կայքն ու API-ն նույն origin-ից են սպասարկվում (չի պահանջվում CORS կարգավորում production-ում)։

Եթե հետագայում փոփոխեք `grigoryansflowers.html`-ը, պատճենեք նոր տարբերակը `shop/templates/shop/index.html`՝ փոխարինելով հին ֆայլը։

## 6. Կապակցում HTML կայքի հետ (ֆոնային տեղեկություն)

`grigoryansflowers.html`-ում ամբողջ տվյալների աշխատանքը արված է մեկ `api` օբյեկտում (ֆայլի սկզբում, `<script>`-ի մեջ)՝

```js
const api={
 products(){...},        // → փոխարինեք fetch(`${API}/products/`)
 saveProducts(p){...},   // ապրանքների փոփոխումն այլևս պետք չէ frontend-ում. արվում է admin-ում
 orders(){...},
 saveOrders(a){...},
 createOrder(o){...}     // → POST ${API}/orders/
};
```

Փոխարինեք localStorage-ագործ ֆունկցիաները API կանչերով, օրինակ՝

```js
const API = "http://127.0.0.1:8000/api"; // production-ում՝ ձեր դոմեյնը

const api = {
  async products(filters={}) {
    const qs = new URLSearchParams(filters).toString();
    const r = await fetch(`${API}/products/?${qs}`);
    return r.json();
  },
  async createOrder(o) {
    const r = await fetch(`${API}/orders/`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(o)
    });
    if (!r.ok) throw new Error("Պատվերը չկատարվեց");
    return r.json();
  }
};
```

Քանի որ `products()`/`createOrder()` այլևս synchronous չեն, HTML-ում `list()`, `home()`, `order()` ֆունկցիաները պետք է դառնան `async` և օգտագործեն `await`։ Եթե ուզում եք, հաջորդ քայլով ես կարող եմ ուղղակիորեն վերագրել `grigoryansflowers.html`-ը այս API-ին միացնելու համար։

Ադմինի HTML էջը (artifact-ի մեջ) այլևս պետք չէ, քանի որ Django admin-ն արդեն անում է այդ աշխատանքը ավելի անվտանգ։ Կարող եք կամ ամբողջությամբ հեռացնել `#/admin` route-ը site-ից, կամ պարզապես redirect անել դեպի `/admin/`։

## 7. Production-ի համար, նախքան գործարկելը

- `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY`-ն փոխեք պատահական արժեքով
- SQLite-ի փոխարեն օգտագործեք PostgreSQL (`DATABASES` կարգավորում `settings.py`-ում)
- `DJANGO_ALLOWED_HOSTS` և `DJANGO_CORS_ORIGINS`-ում նշեք ձեր իրական դոմեյնը
- `OrderViewSet`-ում (`shop/views.py`) `list`/`update`/`destroy`-ի համար օգտագործեք `permissions.IsAdminUser`, որ միայն մուտք գործած ադմինը տեսնի բոլոր պատվերները (`create`-ը թողեք բաց, որ գնորդները կարողանան պատվիրել)
- Telegram ծանուցումների համար լրացրեք `.env`-ում `TELEGRAM_BOT_TOKEN` և `TELEGRAM_CHAT_ID` (`shop/notifications.py`)
- Статик/media ֆայլերի սպասարկման համար (`collectstatic`) և `gunicorn`-ով գործարկման համար կարող եմ օգնել տեղակայման փուլում (օր.՝ Railway, Render, DigitalOcean)

## 8. Ֆայլերի կառուցվածք

```
gf_backend/
├── manage.py
├── requirements.txt
├── .env.example
├── config/            # նախագծի կարգավորումներ
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── shop/              # հիմնական հավելված
    ├── models.py       # Product, Order, OrderItem
    ├── admin.py        # Ադմին հարթակ
    ├── serializers.py  # API-ի տվյալների ձևաչափեր
    ├── views.py        # API endpoint-ներ + FrontendView ("/" → կայք)
    ├── urls.py
    ├── notifications.py
    ├── templates/shop/index.html   # frontend (grigoryansflowers.html)
    └── management/commands/seed_products.py
```
