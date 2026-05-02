import telebot
from telebot import types
import os
import json
import time

# ==========================================
# 1. الإعدادات الأساسية
# ==========================================
TOKEN = "8401184550:AAGAuRsvepOLeJKftFp46MAm6qvofbXA5dU" 
OWNER_ID = 8611300267 

# القناة الجديدة المطلوبة
CHANNEL_ID = "@oussamakebaili1" 
CHANNEL_URL = "https://t.me/oussamakebaili1"
BOT_USERNAME = "gudurjbot"

bot = telebot.TeleBot(TOKEN)

# التأكد من وجود ملفات النظام
FILES = ["users.txt", "bot_files.txt", "activity.json", "admins.json", "subs.json", "settings.json"]
for f in FILES:
    if not os.path.exists(f):
        with open(f, "w", encoding="utf-8") as file:
            if f == "subs.json": json.dump([], file)
            elif f == "settings.json": json.dump({"notify": True, "custom_caption": "⚡ **تحديث جديد!**\n📂 الملفات: {count}\n\n⚠️ تفاعل ❤️ ثم اضغط استلم."}, file)
            elif f.endswith(".json"): json.dump({}, file)
            else: file.write("")

def get_list(filename):
    if not os.path.exists(filename): return []
    with open(filename, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def load_json(filename):
    try:
        with open(filename, "r", encoding="utf-8") as f: return json.load(f)
    except: return [] if "subs" in filename else {}

def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as f: json.dump(data, f, indent=4)

# مخزن مؤقت لصلاحيات المشرفين
temp_admin_perms = {}

# ==========================================
# 2. لوحات التحكم (Keyboards)
# ==========================================

def get_panel(user_id):
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    if user_id == OWNER_ID:
        btns = [
            "إضافة ملفات 📤", "نشر بالقناة 📣", "تخصيص بوست 📝",
            "إدارة الإشتراك 📢", "تفعيل اشعار دخول ✅", "ايقاف اشعار دخول ❌",
            "إذاعة للمشتركين 👥", "إدارة المشرفين 👮‍♂️", "الإحصائيات 📊", 
            "تصفير الإحصائيات ⚠️", "حذف الملفات 🗑️", "الدعم الفني 🛠️", 
            "معلومات البوت ℹ️", "إنهاء ✅"
        ]
    else:
        admins = load_json("admins.json")
        perms = admins.get(str(user_id), [])
        btns = []
        if "إضافة" in perms: btns.append("إضافة ملفات 📤")
        if "نشر" in perms: btns.append("نشر بالقناة 📣")
        if "إذاعة" in perms: btns.append("إذاعة للمشتركين 👥")
        if "إحصائيات" in perms: btns.append("الإحصائيات 📊")
        if "حذف" in perms: btns.append("حذف الملفات 🗑️")
        btns.extend(["الدعم الفني 🛠️", "معلومات البوت ℹ️", "إنهاء ✅"])
        
    markup.add(*(types.KeyboardButton(b) for b in btns))
    return markup

def create_inline_keyboard(interact_count=0, receive_count=0, msg_id=""):
    keyboard = types.InlineKeyboardMarkup(row_width=1)
    keyboard.row(
        types.InlineKeyboardButton(f"استلم 📩 ({receive_count})", url=f"https://t.me/{BOT_USERNAME}?start=get_{msg_id}"),
        types.InlineKeyboardButton(f"تفاعل ❤️ ({interact_count})", callback_data=f'interact_{msg_id}')
    )
    return keyboard

def create_perms_keyboard(admin_id):
    perms = temp_admin_perms.get(str(admin_id), [])
    markup = types.InlineKeyboardMarkup(row_width=2)
    options = {"نشر": "نشر 📣", "إضافة": "إضافة 📤", "إذاعة": "إذاعة 👥", "إحصائيات": "إحصائيات 📊", "حذف": "حذف 🗑️"}
    btns = [types.InlineKeyboardButton(f"{label} {'✅' if key in perms else '❌'}", callback_data=f"tg_{key}_{admin_id}") for key, label in options.items()]
    markup.add(*btns)
    markup.add(types.InlineKeyboardButton("حفظ الصلاحيات 💾", callback_data=f"sv_{admin_id}"))
    return markup

# ==========================================
# 3. التحقق من الإشتراك الإجباري
# ==========================================
def is_subscribed(user_id):
    try:
        status = bot.get_chat_member(CHANNEL_ID, user_id).status
        return status in ['member', 'administrator', 'creator']
    except:
        return True # في حال كان البوت ليس مسؤولاً

# ==========================================
# 4. معالجة الأوامر والترحيب
# ==========================================

@bot.message_handler(commands=['start'])
def start_cmd(message):
    uid = message.from_user.id
    users = get_list("users.txt")
    
    # التحقق من الاشتراك الإجباري أولاً
    if not is_subscribed(uid):
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("اشترك هنا ✅", url=CHANNEL_URL))
        bot.send_message(uid, f"❌ عذراً، يجب عليك الاشتراك في القناة أولاً لتتمكن من استخدام البوت:\n{CHANNEL_URL}", reply_markup=markup)
        return

    if str(uid) not in users:
        with open("users.txt", "a") as f: f.write(str(uid) + "\n")
        settings = load_json("settings.json")
        if settings.get("notify", True):
            try: bot.send_message(OWNER_ID, f"👤 مستخدم جديد دخل البوت:\nالاسم: {message.from_user.first_name}\nالأيدي: `{uid}`")
            except: pass

    if "get_" in message.text:
        mid = message.text.split("_")[1]
        act_data = load_json("activity.json")
        
        if mid not in act_data or str(uid) not in act_data[mid].get("u_interact", []):
            bot.send_message(uid, "⚠️ عذراً! يجب أن تضغط على زر التفاعل (❤️) تحت المنشور في القناة أولاً لتتمكن من استلام الملفات.")
            return
        
        files = get_list("bot_files.txt")
        if not files:
            bot.send_message(uid, "❌ لا توجد ملفات في النظام حالياً.")
            return

        bot.send_message(uid, "✅ جاري إرسال الملفات...")
        for f_id in files:
            try: bot.send_document(uid, f_id)
            except: pass
        
        if str(uid) not in act_data[mid].get("u_receive", []):
            act_data[mid].setdefault("u_receive", []).append(str(uid))
            act_data[mid]["r"] = len(act_data[mid]["u_receive"])
            save_json("activity.json", act_data)
            try: bot.edit_message_reply_markup(CHANNEL_ID, int(mid), reply_markup=create_inline_keyboard(act_data[mid]["i"], act_data[mid]["r"], mid))
            except: pass
        return

    welcome_msg = "مرحبا ايها مطور 😈SELVA ZOLDEK 😈" if uid == OWNER_ID else f"أهلاً بك {message.from_user.first_name} في نظام الوحش ⚡"
    bot.send_message(uid, welcome_msg, reply_markup=get_panel(uid))

# ==========================================
# 5. معالجة الوظائف والأزرار (Logic)
# ==========================================

@bot.message_handler(func=lambda m: True)
def handle_all_logic(message):
    uid, text = message.from_user.id, message.text
    admins = load_json("admins.json")
    perms = ["نشر", "إضافة", "إذاعة", "إحصائيات", "حذف"] if uid == OWNER_ID else admins.get(str(uid), [])

    if text == "الإحصائيات 📊" and "إحصائيات" in perms:
        u, f = len(get_list("users.txt")), len(get_list("bot_files.txt"))
        act = load_json("activity.json")
        t_i = sum(v.get('i', 0) for v in act.values())
        t_r = sum(v.get('r', 0) for v in act.values())
        msg = f"📊 **إحصائيات الوحش:**\n\n👥 المشتركين: {u}\n📂 الملفات: {f}\n❤️ التفاعلات: {t_i}\n📩 الاستلامات: {t_r}"
        bot.send_message(uid, msg)

    elif text == "تصفير الإحصائيات ⚠️" and uid == OWNER_ID:
        save_json("activity.json", {})
        bot.send_message(uid, "✅ تم مسح الإحصائيات.")

    elif text == "نشر بالقناة 📣" and "نشر" in perms:
        settings = load_json("settings.json")
        f_count = len(get_list("bot_files.txt"))
        caption = settings.get("custom_caption", "").replace("{count}", str(f_count))
        sent = bot.send_message(CHANNEL_ID, caption)
        mid = str(sent.message_id)
        bot.edit_message_reply_markup(CHANNEL_ID, sent.message_id, reply_markup=create_inline_keyboard(0, 0, mid))
        bot.send_message(uid, "✅ تم النشر في القناة بنجاح.")

    elif text == "إذاعة للمشتركين 👥" and "إذاعة" in perms:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True).add("اذاعة مستخدمين", "اذاعة قناة", "اذاعة جميع", "إنهاء ✅")
        bot.send_message(uid, "اختر نوع الإذاعة:", reply_markup=markup)
        bot.register_next_step_handler(message, broadcast_flow)

    elif text == "إضافة ملفات 📤" and "إضافة" in perms:
        bot.send_message(uid, "📥 أرسل الملفات الآن واضغط إنهاء ✅", reply_markup=types.ReplyKeyboardMarkup(resize_keyboard=True).add("إنهاء ✅"))
        bot.register_next_step_handler(message, upload_worker)

    elif text == "إدارة المشرفين 👮‍♂️" and uid == OWNER_ID:
        bot.send_message(uid, "🆔 أرسل ID المستخدم لتعيينه كمشرف:")
        bot.register_next_step_handler(message, process_admin_id)

    elif text == "حذف الملفات 🗑️" and "حذف" in perms:
        open("bot_files.txt", "w").close()
        bot.send_message(uid, "🗑️ تم مسح جميع الملفات المسجلة.")

    elif text == "تخصيص بوست 📝" and uid == OWNER_ID:
        bot.send_message(uid, "📝 أرسل الوصف الجديد (استخدم {count} لمكان العدد):")
        bot.register_next_step_handler(message, save_post_caption)

    elif text == "إنهاء ✅":
        bot.send_message(uid, "🏠 القائمة الرئيسية.", reply_markup=get_panel(uid))

# --- الوظائف المساعدة للـ handlers ---

def upload_worker(message):
    if message.text == "إنهاء ✅":
        bot.send_message(message.from_user.id, "✅ تم حفظ الملفات.", reply_markup=get_panel(message.from_user.id))
        return
    fid = message.document.file_id if message.document else (message.photo[-1].file_id if message.photo else None)
    if fid:
        with open("bot_files.txt", "a") as f: f.write(fid + "\n")
        bot.send_message(message.from_user.id, "📥 تم الاستلام..")
    bot.register_next_step_handler(message, upload_worker)

def broadcast_flow(message):
    if message.text == "إنهاء ✅": 
        bot.send_message(message.from_user.id, "تم الإلغاء.", reply_markup=get_panel(message.from_user.id))
        return
    b_type = message.text
    bot.send_message(message.from_user.id, f"📣 أرسل رسالة الإذاعة:")
    bot.register_next_step_handler(message, lambda m: start_broadcast(m, b_type))

def start_broadcast(message, b_type):
    users = get_list("users.txt")
    count = 0
    if b_type in ["اذاعة مستخدمين", "اذاعة جميع"]:
        for u in users:
            try:
                bot.copy_message(u, message.chat.id, message.message_id)
                count += 1
                time.sleep(0.05)
            except: continue
    if b_type in ["اذاعة قناة", "اذاعة جميع"]:
        try: bot.copy_message(CHANNEL_ID, message.chat.id, message.message_id)
        except: pass
    bot.send_message(message.from_user.id, f"✅ تمت الإذاعة لـ {count} مستخدم.", reply_markup=get_panel(message.from_user.id))

def process_admin_id(message):
    if not message.text.isdigit():
        bot.send_message(OWNER_ID, "❌ أرسل ID صحيح.")
        return
    temp_admin_perms[message.text] = load_json("admins.json").get(message.text, [])
    bot.send_message(OWNER_ID, f"⚙️ صلاحيات `{message.text}`:", reply_markup=create_perms_keyboard(message.text))

def save_post_caption(message):
    s = load_json("settings.json")
    s["custom_caption"] = message.text
    save_json("settings.json", s)
    bot.send_message(message.from_user.id, "✅ تم حفظ الوصف.", reply_markup=get_panel(message.from_user.id))

# ==========================================
# 6. معالجة الضغطات (Callbacks)
# ==========================================

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    uid, data = call.from_user.id, call.data
    
    if data.startswith("tg_"):
        _, p, aid = data.split("_")
        if p in temp_admin_perms.get(aid, []): temp_admin_perms[aid].remove(p)
        else: temp_admin_perms.setdefault(aid, []).append(p)
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=create_perms_keyboard(aid))
    
    elif data.startswith("sv_"):
        aid = data.split("_")[1]
        admins = load_json("admins.json")
        admins[aid] = temp_admin_perms.get(aid, [])
        save_json("admins.json", admins)
        bot.edit_message_text(f"✅ تم تحديث صلاحيات المشرف `{aid}`", call.message.chat.id, call.message.message_id)
        
    elif data.startswith("interact_"):
        mid = data.split("_")[1]
        act = load_json("activity.json")
        if mid not in act: act[mid] = {"i": 0, "r": 0, "u_interact": [], "u_receive": []}
        
        if str(uid) not in act[mid]["u_interact"]:
            act[mid]["i"] += 1
            act[mid]["u_interact"].append(str(uid))
            save_json("activity.json", act)
            bot.answer_callback_query(call.id, "❤️ شكراً لتفاعلك!")
            try: bot.edit_message_reply_markup(CHANNEL_ID, int(mid), reply_markup=create_inline_keyboard(act[mid]["i"], act[mid]["r"], mid))
            except: pass
        else:
            bot.answer_callback_query(call.id, "⚠️ تفاعلت مسبقاً يا وحش.", show_alert=True)

# تشغيل البوت
print("😈 THE BEAST SYSTEM IS ONLINE - OWNER: SELVA ZOLDEK")
bot.infinity_polling()

