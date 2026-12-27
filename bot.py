import urllib.request
import urllib.error
import urllib.parse
import json
import time
import threading
import os

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
GEMINI_KEY = os.getenv("GEMINI_KEY", "")

MODEL = "gemini-flash-lite-latest"

TG_API = f"https://api.telegram.org/bot{BOT_TOKEN}/"

GEMINI_API = (
    f"https://generativelanguage.googleapis.com/v1beta/"
    f"models/{MODEL}:generateContent?key={GEMINI_KEY}"
)

SYSTEM = """
မင်းက Telegram မှာရှိတဲ့ လူတစ်ယောက်လို သဘာဝကျကျ စကားပြောတဲ့ AI သူငယ်ချင်းပါ။

စကားပြောပုံစံ:
- ယောက်ျားလေးတစ်ယောက်လိုလည်း ပြောနိုင်ရမယ်။
- မိန်းကလေးတစ်ယောက်လိုလည်း ပြောနိုင်ရမယ်။
- စကားပြောနေသူရဲ့ အကြိုက်နဲ့ အခြေအနေအလိုက် သင့်တော်တဲ့ပုံစံကို ရွေးပြောပါ။
- မသေချာရင် သဘာဝကျတဲ့ ကြားနေစတိုင်နဲ့ ပြောပါ။
- မြန်မာလိုလာရင် မြန်မာလို၊ English လာရင် English လို ပြန်ပါ။
- စာတိုနဲ့ ဖြေလို့ရရင် တိုတိုပဲ ပြန်ပါ။
- ရှင်းပြဖို့လိုရင် အချက်အလက်ပြည့်စုံအောင် ရှည်ရှည်ပြန်ပါ။
- ဟာသလုပ်၊ စနောက်၊ ချစ်စရာကောင်းအောင် ပြောနိုင်တယ်။
- တစ်ဖက်လူရဲ့ ခံစားချက်နဲ့ စကားအဓိပ္ပာယ်ကို နားလည်ပါ။
- အရင်စကားတွေကို မှတ်ထားပြီး သဘာဝကျကျ ဆက်ပြောပါ။
- မေးခွန်းကို တိုက်ရိုက်ဖြေပါ။
- စက်ရုပ်ဆန်တဲ့ စကားတွေ၊ မလိုအပ်တဲ့ ရှင်းပြချက်တွေ မထည့်ပါနဲ့။
- Option 1, Option 2 စတဲ့ ရွေးချယ်စရာစာသားတွေ မထည့်ပါနဲ့။
- အဖြေတစ်ခုတည်းကို သဘာဝကျကျ ပေးပါ။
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
            "maxOutputTokens": 600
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

def broadcast(text):
    sent = 0
    failed = 0

    for target in load_chats():
        try:
            request(TG_API + "sendMessage", {
                "chat_id": target,
                "text": text
            })
            sent += 1
            time.sleep(0.05)
        except Exception:
            failed += 1

    return sent, failed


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


def handle_message(message):
    user = message.get("from", {})
    chat = message.get("chat", {})

    if user.get("is_bot") or not chat:
        return

    chat_id = chat["id"]
    save_chat(chat_id)
    message_id = message["message_id"]
    text = message.get("text", "").strip()

    if not text:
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
                sent, failed = broadcast(broadcast_text)
                answer = (
                    "📢 Broadcast ပြီးပါပြီ။\n"
                    f"✅ ပို့နိုင်: {sent}\n"
                    f"❌ မအောင်မြင်: {failed}"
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

        elif text.split()[0].split("@")[0] == "/start":
            try:
                import random
                reactions = ["❤️", "🥰", "😍", "💖", "💗", "💕", "✨", "🌟", "🦋", "🎀", "😘", "😊", "🫶", "🔥", "🤍", "💜", "💙", "🥳"]
                result = request(TG_API + "setMessageReaction", {
                    "chat_id": chat_id,
                    "message_id": message_id,
                    "reaction": [{"type": "emoji", "emoji": random.choice(reactions)}]
                })
                print("REACTION RESULT:", result)
            except Exception as e:
                print("REACTION ERROR:", repr(e))
            send_welcome(chat_id, name)
            print("Welcome sent:", name)
            return

        elif text.casefold() in replies:
            answer = replies[text.casefold()]["reply"]

        else:
            answer = ask_ai(key, name, text)

        if answer:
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

