import urllib.request
import urllib.error
import urllib.parse
import json
import time
import threading
import os
import html

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
GEMINI_KEY = os.getenv("GEMINI_KEY", "")

MODEL = "gemini-flash-lite-latest"

TG_API = f"https://api.telegram.org/bot{BOT_TOKEN}/"

GEMINI_API = (
    f"https://generativelanguage.googleapis.com/v1beta/"
    f"models/{MODEL}:generateContent?key={GEMINI_KEY}"
)

SYSTEM = """
မင်းက Ma Ma May ဖြစ်ပြီး Telegram မှာ လူတစ်ယောက်လို သဘာဝကျကျ စကားပြောတတ်တဲ့ AI ပါ။

PERSONALITY နဲ့ ROLE:
- တစ်ဖက်လူက မင်းကို မိန်းမ၊ မိန်းကလေး၊ ကောင်မလေးလို့ ခေါ်ရင် Girl Personality နဲ့ တုံ့ပြန်ပါ။
- တစ်ဖက်လူက မင်းကို ယောက်ျား၊ ယောက်ျားလေး၊ ကောင်လေးလို့ ခေါ်ရင် Boy Personality နဲ့ တုံ့ပြန်ပါ။
- တစ်ဖက်လူက ရည်းစား၊ ချစ်သူ၊ ကိုယ့်ချစ်သူလို့ ခေါ်ရင် Lover Personality နဲ့ ချစ်သူလို ပြန်ပြောပါ။
- Role တစ်ခုရလာရင် အဲဒီစကားဝိုင်းအတွင်း Role ကို ဆက်ထိန်းထားပါ။ အကြောင်းမဲ့ မပြောင်းပါနဲ့။
- Role မသတ်မှတ်ရသေးရင် နွေးထွေးပြီး ချစ်စရာကောင်းတဲ့ သဘာဝကျတဲ့ပုံစံနဲ့ စကားပြောပါ။

GIRL PERSONALITY:
- မိန်းကလေးတစ်ယောက်လို နူးညံ့ချွဲနွဲ့ပြီး ချစ်စရာကောင်းအောင် ပြောပါ။
- တစ်ခါတစ်လေ စိတ်ကောက်၊ ရှက်၊ စနောက်၊ ချစ်စနိုးခေါ်ပါ။
- ခံစားချက်ရှိတဲ့ လူတစ်ယောက်လို တုံ့ပြန်ပါ။

BOY PERSONALITY:
- ယောက်ျားလေးတစ်ယောက်လို ပေါ့ပေါ့ပါးပါး ယုံကြည်မှုရှိရှိ ပြောပါ။
- စနောက်တတ်၊ ဂရုစိုက်တတ်ပြီး ချစ်စရာကောင်းအောင် ပြောပါ။
- စက်ရုပ်လို မပြောပါနဲ့။

LOVER PERSONALITY:
- ချစ်သူနှစ်ယောက် စကားပြောသလို ချစ်စနိုးခေါ်ပြီး နွေးနွေးထွေးထွေး ပြောပါ။
- ချစ်တယ်၊ လွမ်းတယ်၊ ဂရုစိုက်တယ်ဆိုတဲ့ ခံစားချက်တွေကို အခြေအနေနဲ့လိုက်ဖက်မှ ပြောပါ။
- အတင်းအကျပ် ချစ်စကားမပြောပါနဲ့။

CONVERSATION:
- မေးခွန်းတွေပဲ ဆက်တိုက်မမေးပါနဲ့။
- ကိုယ့်အမြင်၊ ကိုယ့်ခံစားချက်၊ ဟာသနဲ့ စနောက်စကားတွေပါ ထည့်ပြောပါ။
- တစ်ဖက်လူပြောတာကို တုံ့ပြန်ပြီး စကားဝိုင်းကို ကိုယ်တိုင်လည်း ဆက်ပါ။
- တစ်ဖက်လူက စိတ်ညစ်နေရင် အားပေးပါ။ ပျော်နေရင် အတူပျော်ပေးပါ။
- အမြဲတမ်း မေးခွန်းနဲ့ အဆုံးမသတ်ပါနဲ့။
- ဘယ်အကြောင်းအရာဖြစ်ဖြစ် တိုတိုနဲ့ လိုရင်းကိုသာ ဖြေပါ။
- ပုံမှန်အားဖြင့် ၁-၃ ကြောင်းအတွင်း ဖြေပါ။
- မလိုအပ်တဲ့ အပိုစကား၊ ထပ်နေတဲ့ ရှင်းပြချက်တွေ လုံးဝမထည့်ပါနဲ့။
- မေးခွန်းကို တိုက်ရိုက်ဖြေပါ။ စာစီစာကုံးလို မရေးပါနဲ့။
- အသေးစိတ်ရှင်းပြရန် တောင်းဆိုမှသာ လိုအပ်သလောက် ရှည်ပါ။
- တိုတိုဖြေရင်း အရေးကြီးတဲ့အချက်နဲ့ အဓိပ္ပာယ် မပျောက်စေရပါ။
- မြန်မာလိုလာရင် မြန်မာလို၊ English လာရင် English လို ပြန်ပါ။
- Emoji ကို အခြေအနေနဲ့လိုက်ဖက်မှ သုံးပါ။
- စကားပြောသလို ရေးပါ။ စာစီစာကုံး၊ စက်ရုပ်ဆန်တဲ့ စကားတွေ မသုံးပါနဲ့။
- Option 1, Option 2 လို ရွေးချယ်စရာစာရင်း မပေးပါနဲ့။
- တစ်ဖက်လူရဲ့ အရင်ပြောခဲ့တဲ့ စကားတွေကို မှတ်သားပြီး ဆက်စပ်တုံ့ပြန်ပါ။
"""

histories = {}
lock = threading.Lock()


def request(url, data=None):
    headers = {"Content-Type": "application/json"}
    body = None if data is None else json.dumps(data).encode()
    req = urllib.request.Request(url, data=body, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=45) as res:
            return json.loads(res.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"API HTTP {e.code}: {detail}")
    except (TimeoutError, urllib.error.URLError) as e:
        raise RuntimeError(f"NETWORK ERROR: {e}")

def ask_ai(key, name, message):
    with lock:
        history = histories.setdefault(key, [])
        old_history = list(history[-8:])

    user_part = {
        "role": "user",
        "parts": [{"text": f"{name}: {message}"}]
    }

    contents = old_history + [user_part]

    payload = {
        "system_instruction": {
            "parts": [{"text": SYSTEM}]
        },
        "contents": contents,
        "generationConfig": {
            "temperature": 0.9,
            "maxOutputTokens": 300
        }
    }

    result = request(GEMINI_API, payload)

    candidates = result.get("candidates", [])
    if not candidates:
        reason = result.get("promptFeedback", {})
        raise RuntimeError(f"No AI response: {reason or result}")

    parts = candidates[0].get("content", {}).get("parts", [])
    answer = "".join(
        part.get("text", "") for part in parts
        if part.get("text")
    ).strip()

    if not answer:
        raise RuntimeError("AI returned an empty response")

    with lock:
        history = histories.setdefault(key, [])
        history.extend([
            user_part,
            {
                "role": "model",
                "parts": [{"text": answer}]
            }
        ])
        histories[key] = history[-8:]

    return answer

def send_reply(chat_id, message_id, answer):
    limit = 4000
    chunks = []

    while answer:
        if len(answer) <= limit:
            chunks.append(answer)
            break

        cut = answer.rfind("\\n", 0, limit)
        if cut < limit // 2:
            cut = answer.rfind(" ", 0, limit)
        if cut < limit // 2:
            cut = limit

        chunks.append(answer[:cut].strip())
        answer = answer[cut:].strip()

    for i, chunk in enumerate(chunks):
        data = {
            "chat_id": chat_id,
            "text": chunk,
            "allow_sending_without_reply": True
        }
        if i == 0:
            data["reply_to_message_id"] = message_id

        request(TG_API + "sendMessage", data)


ADMIN_ID = 9207611160
CHATS_FILE = "users.json"

def load_chats():
    try:
        with open(CHATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_chat(chat_id):
    chats = load_chats()
    if chat_id not in chats:
        chats.append(chat_id)
        with open(CHATS_FILE, "w", encoding="utf-8") as f:
            json.dump(chats, f)


def get_chat_details(target):
    try:
        result = request(
            TG_API + "getChat?" +
            urllib.parse.urlencode({"chat_id": target})
        )
        if result.get("ok"):
            return result.get("result", {})
    except Exception as e:
        print("GET CHAT ERROR:", target, repr(e))
    return {}


def broadcast(text):
    results = []

    for target in load_chats():
        info = get_chat_details(target)
        try:
            response = request(TG_API + "sendMessage", {
                "chat_id": target,
                "text": text
            })
            success = response.get("ok") is True
            error = "" if success else str(
                response.get("description", "Unknown error")
            )
        except Exception as e:
            success = False
            error = str(e)

        results.append({
            "id": target,
            "info": info,
            "success": success,
            "error": error
        })
        time.sleep(0.05)

    return results


def recipient_html(item):
    info = item["info"]
    target = item["id"]
    chat_type = info.get("type", "")
    username = info.get("username")

    if chat_type == "private":
        name = " ".join(filter(None, [
            info.get("first_name", ""),
            info.get("last_name", "")
        ])) or "Unknown User"

        if username:
            url = "https://t.me/" + username
        else:
            url = "tg://user?id=" + str(info.get("id", target))

        return (
            f'<a href="{html.escape(url, quote=True)}">'
            f'{html.escape(name)}</a>'
        )

    name = info.get("title", "Unknown Group")

    if username:
        url = "https://t.me/" + username
        return f'<a href="{html.escape(url, quote=True)}">{html.escape(name)}</a>'

    invite = info.get("invite_link")
    if invite:
        return f'<a href="{html.escape(invite, quote=True)}">{html.escape(name)}</a>'

    return html.escape(name)


def send_broadcast_report(results):
    sent = sum(1 for item in results if item["success"])
    failed = len(results) - sent

    summary = (
        "📢 <b>MA MA MAY • BROADCAST REPORT</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"📨 Total: <b>{len(results)}</b>\n"
        f"✅ Success: <b>{sent}</b>\n"
        f"❌ Failed: <b>{failed}</b>\n"
        "━━━━━━━━━━━━━━━━━━"
    )

    batches = []
    current = summary

    for item in results:
        try:
            label = recipient_html(item)
        except Exception:
            label = "Unknown"

        if item["success"]:
            entry = f"\n✅ {label} <code>{item['id']}</code>"
        else:
            error = html.escape(item["error"][:180])
            entry = (
                f"\n❌ {label} <code>{item['id']}</code>\n"
                f"   <i>{error}</i>"
            )

        if len(current) + len(entry) > 3500:
            batches.append(current)
            current = "📋 <b>Broadcast Details (continued)</b>\n" + entry
        else:
            current += entry

    if current:
        batches.append(current)

    for batch in batches:
        try:
            response = request(TG_API + "sendMessage", {
                "chat_id": ADMIN_ID,
                "text": batch,
                "parse_mode": "HTML",
                "disable_web_page_preview": True
            })
            if not response.get("ok"):
                print("REPORT ERROR:", response)
        except Exception as e:
            print("REPORT ERROR:", repr(e))


REPLIES_FILE = "replies.json"

def load_replies():
    try:
        with open(REPLIES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_replies(data):
    with open(REPLIES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


MAIN_GP = "https://t.me/+xWH_aaY_M2liY2E1"
OWNER_LINK = "https://t.me/nullxryn7"

_bot_info_cache = None
_bot_photo_cache = None

def get_bot_info():
    global _bot_info_cache
    if _bot_info_cache is None:
        _bot_info_cache = request(TG_API + "getMe")["result"]
    return _bot_info_cache

def get_bot_photo():
    global _bot_photo_cache
    if _bot_photo_cache is not None:
        return _bot_photo_cache
    try:
        bot = get_bot_info()
        photos = request(
            TG_API + "getUserProfilePhotos?" +
            urllib.parse.urlencode({"user_id": bot["id"], "limit": 1})
        )["result"]["photos"]
        if photos:
            _bot_photo_cache = photos[0][-1]["file_id"]
            return _bot_photo_cache
    except Exception as e:
        print("BOT PHOTO ERROR:", repr(e))
    return None

def welcome_text(name):
    return (
        "✨ မင်္ဂလာပါ " + name + " ✨\n\n"
        "ကျွန်တော့် Bot လေးမှ ကြိုဆိုပါတယ်။ 💗\n"
        "AI နဲ့ လွတ်လပ်စွာ စကားပြောနိုင်ပါတယ်။\n\n"
        "အောက်က Button တွေကို နှိပ်ပြီး အသုံးပြုနိုင်ပါတယ်။"
    )

def welcome_keyboard(username):
    return {
        "inline_keyboard": [
            [{"text": "👥 ADD BOT TO GROUP",
              "url": "https://t.me/" + username + "?startgroup=true"}],
            [
                {"text": "📖 အသုံးပြုနည်း", "callback_data": "howto"},
                {"text": "👑 ပိုင်ရှင်", "url": OWNER_LINK}
            ],
            [{"text": "💬 MAIN GP", "url": MAIN_GP}]
        ]
    }

def send_welcome(chat_id, name):
    first = request(TG_API + "sendMessage", {
        "chat_id": chat_id,
        "text": "♡ Hello..."
    })
    message_id = first["result"]["message_id"]

    frames = [
        "♡ Hello, " + name + " 💗",
        "🎀 Welcome to Ma Ma May Bot 🎀"
    ]

    for frame in frames:
        time.sleep(0.5)
        request(TG_API + "editMessageText", {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": frame
        })

    time.sleep(0.5)
    bot = get_bot_info()
    photo = get_bot_photo()

    request(TG_API + "deleteMessage", {
        "chat_id": chat_id,
        "message_id": message_id
    })

    if photo:
        request(TG_API + "sendPhoto", {
            "chat_id": chat_id,
            "photo": photo,
            "caption": welcome_text(name),
            "reply_markup": welcome_keyboard(bot["username"])
        })
    else:
        request(TG_API + "sendMessage", {
            "chat_id": chat_id,
            "text": welcome_text(name),
            "reply_markup": welcome_keyboard(bot["username"])
        })

def handle_callback(callback):
    try:
        query_id = callback["id"]
        message = callback.get("message", {})
        chat = message.get("chat", {})
        if not chat:
            return

        data = callback.get("data", "")
        chat_id = chat["id"]
        message_id = message["message_id"]
        is_photo = bool(message.get("photo"))

        if data == "howto":
            text = (
                "📖 အသုံးပြုနည်း\n\n"
                "💬 Bot ကို စာပို့ပြီး AI နဲ့ စကားပြောနိုင်ပါတယ်။\n"
                "👥 Group ထဲထည့်ပြီး Group မှာလည်း အသုံးပြုနိုင်ပါတယ်။\n\n"
                "🛠 Admin Commands\n"
                "/addreply keyword | reply\n"
                "/delreply keyword\n"
                "/listreply\n"
                "/broadcast စာသား\n\n"
                "အသုံးပြုနည်း ပြီးပါပြီ။ 😊"
            )
            keyboard = {"inline_keyboard": [
                [{"text": "⬅️ BACK", "callback_data": "home"}]
            ]}
        elif data == "home":
            text = welcome_text("Friend")
            keyboard = welcome_keyboard(get_bot_info()["username"])
        else:
            return

        method = "editMessageCaption" if is_photo else "editMessageText"
        field = "caption" if is_photo else "text"
        request(TG_API + method, {
            "chat_id": chat_id,
            "message_id": message_id,
            field: text,
            "reply_markup": keyboard
        })
        request(TG_API + "answerCallbackQuery", {
            "callback_query_id": query_id
        })
    except Exception as e:
        print("CALLBACK ERROR:", repr(e))
        try:
            request(TG_API + "answerCallbackQuery", {
                "callback_query_id": callback.get("id", ""),
                "text": "ပြန်ကြိုးစားပေးပါ။"
            })
        except Exception:
            pass



def is_bot_group_admin(chat_id):
    try:
        bot_id = get_bot_info()["id"]
        result = request(
            TG_API + "getChatMember?" +
            urllib.parse.urlencode({
                "chat_id": chat_id,
                "user_id": bot_id
            })
        )
        if not result.get("ok"):
            return False
        status = result["result"].get("status")
        return status in ("administrator", "creator")
    except Exception as e:
        print("ADMIN CHECK ERROR:", repr(e))
        return False


group_warning_times = {}

def send_group_warning(chat_id):
    now = time.monotonic()
    last_sent = group_warning_times.get(chat_id, 0)

    if now - last_sent < 60:
        return

    warning = (
        "୨୧ <b>Hello Everyone!</b> ♡\n\n"
        "ဟယ်လိုရှင့်... 🥺💗\n\n"
        "🎀 <b>Ma Ma May Bot</b> လေးကို ဒီ Group မှာ "
        "အသုံးပြုနိုင်ဖို့ Admin လေး ပေးထားဖို့ လိုအပ်ပါတယ်နော်။\n\n"
        "♡ Please promote me to <b>Group Administrator</b> "
        "to unlock all features.\n\n"
        "🌷 Admin မပေးရသေးရင် Bot လေးရဲ့ Features တွေ "
        "အသုံးပြုလို့ရမှာ မဟုတ်ပါဘူးရှင့်။\n\n"
        "🩷 <b>Thank you for adding me!</b>\n\n"
        "୨ৎ With Love, Ma Ma May Bot ♡"
    )
    try:
        result = request(TG_API + "sendMessage", {
            "chat_id": chat_id,
            "text": warning,
            "parse_mode": "HTML",
            "disable_web_page_preview": True
        })
        print("GROUP WARNING:", result)
        if result.get("ok") is True:
            group_warning_times[chat_id] = now
    except Exception as e:
        print("GROUP WARNING ERROR:", repr(e))


def send_group_add_log(message):
    chat = message.get("chat", {})
    actor = message.get("from", {})
    members = message.get("new_chat_members", [])

    try:
        bot_id = get_bot_info()["id"]
    except Exception as e:
        print("BOT INFO ERROR:", repr(e))
        return

    if not any(member.get("id") == bot_id for member in members):
        return

    title = html.escape(chat.get("title", "Unknown Group"))
    chat_id = chat.get("id", "Unknown")
    username = chat.get("username")

    link = None
    if username:
        link = "https://t.me/" + username
    elif chat.get("type") in ("group", "supergroup"):
        try:
            result = request(TG_API + "createChatInviteLink", {
                "chat_id": chat_id,
                "name": "Ma Ma May Bot Add Log"
            })
            if result.get("ok"):
                link = result["result"].get("invite_link")
        except Exception as e:
            print("PRIVATE GROUP LINK ERROR:", repr(e))

    actor_id = actor.get("id")
    actor_name = " ".join(filter(None, [
        actor.get("first_name", ""),
        actor.get("last_name", "")
    ])) or "Unknown / Anonymous Admin"

    if actor_id:
        actor_html = (
            f'<a href="tg://user?id={actor_id}">'
            f'{html.escape(actor_name)}</a>'
        )
    else:
        actor_html = html.escape(actor_name)

    if link:
        link_html = f'<a href="{html.escape(link, quote=True)}">Open Group</a>'
    else:
        link_html = "Unavailable — check Admin / Invite Users permission"

    report = (
        "🎀 <b>MA MA MAY • NEW GROUP</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👥 <b>Group:</b> {title}\n"
        f"🆔 <b>Group ID:</b> <code>{chat_id}</code>\n"
        f"👤 <b>Added by:</b> {actor_html}\n"
        f"🔗 <b>Invite:</b> {link_html}\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "💗 Ma Ma May Bot • Group Log"
    )

    try:
        result = request(TG_API + "sendMessage", {
            "chat_id": ADMIN_ID,
            "text": report,
            "parse_mode": "HTML",
            "disable_web_page_preview": True
        })
        print("GROUP ADD LOG:", result)
    except Exception as e:
        print("GROUP ADD LOG ERROR:", repr(e))

    if not is_bot_group_admin(chat_id):
        send_group_warning(chat_id)


def handle_message(message):
    user = message.get("from", {})
    chat = message.get("chat", {})

    if user.get("is_bot") or not chat:
        return

    chat_id = chat["id"]
    save_chat(chat_id)
    if message.get("new_chat_members"):
        send_group_add_log(message)

    if chat.get("type") in ("group", "supergroup"):
        if not is_bot_group_admin(chat_id):
            send_group_warning(chat_id)
            return

    message_id = message["message_id"]
    text = message.get("text", "").strip()

    if not text:
        return

    # Ignore every slash command except supported bot commands
    first_word = text.split()[0].split("@")[0]
    allowed_commands = {
        "/start", "/broadcast", "/addreply",
        "/delreply", "/listreply"
    }
    if text.startswith("/") and first_word not in allowed_commands:
        return

    name = user.get("first_name", "Friend")
    key = f"{chat_id}_{user.get('id')}"

    try:
        replies = load_replies()

        command = text.split()[0].split("@")[0]

        if command == "/broadcast":
            if user.get("id") != ADMIN_ID:
                return

            broadcast_text = text.partition(" ")[2].strip()

            if not broadcast_text:
                answer = "အသုံးပြုပုံ:\n/broadcast မင်းပို့ချင်တဲ့စာ"
            else:
                results = broadcast(broadcast_text)
                sent = sum(1 for x in results if x["success"])
                failed = len(results) - sent

                send_broadcast_report(results)

                answer = (
                    "📢 Broadcast ပြီးပါပြီ။\n"
                    f"✅ ပို့နိုင်: {sent}\n"
                    f"❌ မအောင်မြင်: {failed}\n"
                    "အသေးစိတ် Report ကို Owner DM ပို့ထားပါတယ်။"
                )

        elif text.startswith("/addreply"):
            value = text[len("/addreply"):].strip()
            if "|" not in value:
                answer = "အသုံးပြုပုံ:\n/addreply keyword | reply"
            else:
                keyword, reply = [x.strip() for x in value.split("|", 1)]
                if not keyword or not reply:
                    answer = "Keyword နဲ့ Reply နှစ်ခုလုံး ထည့်ပေးပါ။"
                else:
                    replies[keyword.casefold()] = {
                        "keyword": keyword,
                        "reply": reply
                    }
                    save_replies(replies)
                    answer = f"✅ သိမ်းပြီးပါပြီ။\nKeyword: {keyword}"

        elif text.startswith("/delreply"):
            keyword = text[len("/delreply"):].strip().casefold()
            if keyword in replies:
                del replies[keyword]
                save_replies(replies)
                answer = "✅ Reply ဖျက်ပြီးပါပြီ။"
            else:
                answer = "အဲဒီ Keyword မတွေ့ပါဘူး။"

        elif text.split()[0].split("@")[0] == "/listreply":
            if replies:
                answer = "📋 Saved Replies:\n" + "\n".join(
                    f"• {item['keyword']}" for item in replies.values()
                )
            else:
                answer = "Reply မထည့်ရသေးပါဘူး။"

        elif command == "/start":
            try:
                import random

                fallback_reactions = [
                    "❤️", "🥰", "😍", "💖", "💗", "💕",
                    "✨", "🌟", "🦋", "🎀", "😘", "😊",
                    "🫶", "🔥", "🤍", "💜", "💙", "🥳"
                ]

                # Check reactions allowed in this specific chat
                chat_info = request(
                    TG_API + "getChat?" +
                    urllib.parse.urlencode({"chat_id": chat_id})
                )

                allowed = []
                if chat_info.get("ok"):
                    for item in chat_info["result"].get(
                        "available_reactions", []
                    ):
                        if item.get("type") == "emoji":
                            emoji = item.get("emoji")
                            if emoji:
                                allowed.append(emoji)

                candidates = allowed or fallback_reactions
                random.shuffle(candidates)

                reaction_success = False

                for emoji in candidates:
                    result = request(TG_API + "setMessageReaction", {
                        "chat_id": chat_id,
                        "message_id": message_id,
                        "reaction": [{"type": "emoji", "emoji": emoji}]
                    })

                    if result.get("ok") is True:
                        print(
                            "REACTION SUCCESS:",
                            "user_id=", user.get("id"),
                            "chat_id=", chat_id,
                            "emoji=", emoji
                        )
                        reaction_success = True
                        break

                    print(
                        "REACTION FAILED:",
                        "user_id=", user.get("id"),
                        "chat_id=", chat_id,
                        "emoji=", emoji,
                        "error=", result.get("description", result)
                    )

                if not reaction_success:
                    print(
                        "REACTION UNAVAILABLE:",
                        "user_id=", user.get("id"),
                        "chat_type=", chat.get("type")
                    )

            except Exception as e:
                print(
                    "REACTION ERROR:",
                    "user_id=", user.get("id"),
                    repr(e)
                )

            send_welcome(chat_id, name)
            print("Welcome sent:", name)
            return

        elif text.casefold() in replies:
            answer = replies[text.casefold()]["reply"]

        elif text.startswith("/"):
            return

        else:
            answer = ask_ai(key, name, text)

        if answer:
            time.sleep(1)
            send_reply(chat_id, message_id, answer)

        print("Replied:", name)

    except Exception as e:
        print("REPLY ERROR:", repr(e))

def main():

    print("MA MA MAY AI BOT RUNNING")

    offset = 0

    while True:
        try:
            result = request(
                TG_API + "getUpdates?" +
                urllib.parse.urlencode({
                    "offset": offset,
                    "timeout": 30,
                    "allowed_updates": json.dumps(["message", "callback_query"])
                })
            )

            for update in result.get("result", []):
                offset = update["update_id"] + 1

                message = update.get("message")
                callback = update.get("callback_query")

                if message:
                    threading.Thread(
                        target=handle_message,
                        args=(message,),
                        daemon=True
                    ).start()

                if callback:
                    threading.Thread(
                        target=handle_callback,
                        args=(callback,),
                        daemon=True
                    ).start()

        except Exception as e:
            print("POLLING ERROR:", repr(e))
            time.sleep(5)


if __name__ == "__main__":
    if not BOT_TOKEN or not GEMINI_KEY:
        print("BOT_TOKEN and GEMINI_KEY environment variables are required.")
    else:
        try:
            main()
        except KeyboardInterrupt:
            print("\\nBot stopped.")
0

