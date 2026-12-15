"""
Կամընտիր՝ նոր պատվերի մասին ծանուցում Telegram-ով։
Լրացրեք .env-ում (կամ միջավայրի փոփոխականներով) TELEGRAM_BOT_TOKEN և TELEGRAM_CHAT_ID,
և createOrder-ից հետո ավտոմատ կուղարկվի հաղորդագրություն։
Bot ստեղծելու համար՝ @BotFather Telegram-ում, chat_id ստանալու համար՝ @userinfobot։
"""
import json
import urllib.request

from django.conf import settings


def notify_new_order(order):
    token = settings.TELEGRAM_BOT_TOKEN
    chat_id = settings.TELEGRAM_CHAT_ID
    if not token or not chat_id:
        return  # ծանուցումը կարգավորված չէ. ոչինչ չենք անում

    items_txt = "\n".join(f"• {i.name} × {i.qty}" for i in order.items.all())
    text = (
        f"🌸 Նոր պատվեր #{order.id}\n"
        f"Ստացող՝ {order.receiver_name}, {order.receiver_phone}\n"
        f"Հասցե՝ {order.address}\n"
        f"Ամսաթիվ/ժամ՝ {order.delivery_date} {order.delivery_slot}\n"
        f"{items_txt}\n"
        f"Ընդամենը՝ {order.total} ֏"
    )
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = json.dumps({"chat_id": chat_id, "text": text}).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=5)
    except Exception:
        pass  # արտադրության մեջ՝ գրանցեք log-ում, բայց պատվերի ստեղծումը չձախողեք
