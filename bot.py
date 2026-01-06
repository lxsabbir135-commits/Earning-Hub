import telebot
from telebot import types
import time

# --- কনফিগারেশন ---
token = '8588778396:AAHs6BL6wP-VQQfU7Tn7RHgWmt0HrF0VafE' # এখানে আপনার বট টোকেন দিন
admin_id = 7699156028    # এখানে আপনার আইডি দিন
bot = telebot.TeleBot(token)

# ডাটাবেস (সিম্পল ডিকশনারি)
users = {}
gift_codes = {} # {'CODE123': {'amount': 20, 'limit': 2, 'users': []}}
wrong_attempts = {} # {uid: {'count': 0, 'last_time': 0}}

# --- স্টার্ট কমান্ড ---
@bot.message_handler(commands=['start'])
def start(message):
    uid = message.chat.id
    if uid not in users:
        users[uid] = {
            'verified': False, 'balance': 0, 'withdraw': 0, 
            'ref_by': None, 'refs': 0, 'rest_time': 0
        }
    
    if not users[uid]['verified']:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("💳 পেমেন্ট তথ্য দেখুন", callback_data="show_payment"))
        bot.send_message(uid, "👋 স্বাগতম! বটটি স্টার্ট করতে ১০ টাকা বা ০.১৫$ ফি প্রদান করতে হবে।", reply_markup=markup)
    else:
        main_menu(message)

# --- পেমেন্ট গেটওয়ে ---
@bot.callback_query_handler(func=lambda call: call.data == "show_payment")
def payment_info(call):
    text = (f"📌 **পেমেন্ট পদ্ধতি:**\n\n"
            f"🇧🇩 BKASH/NAGAD: 01647871695 (১০ টাকা)\n"
            f"🇧🇩 Upay: 01864847962 (১০ টাকা)\n"
            f"🔶 BINANCE: `0.15$` (ID: আপনার_বাইনান্স_আইডি)\n\n"
            f"টাকা পাঠানোর পর ট্রানজ্যাকশন নাম্বার/ফোন নাম্বার এবং স্ক্রিনশট দিন।")
    bot.send_message(call.message.chat.id, text)
    bot.send_message(call.message.chat.id, "এখন পেমেন্ট করা নাম্বারটি লিখুন:")
    bot.register_next_step_handler(call.message, get_payment_details)

def get_payment_details(message):
    num = message.text
    bot.send_message(message.chat.id, "এখন পেমেন্টের স্ক্রিনশটটি পাঠান (Image আকারে):")
    bot.register_next_step_handler(message, lambda msg: submit_to_admin(msg, num))

def submit_to_admin(message, num):
    if message.content_type != 'photo':
        bot.send_message(message.chat.id, "❌ ভুল! শুধু ছবি পাঠান। আবার শুরু করুন /start")
        return
    
    uid = message.chat.id
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ APPROVE", callback_data=f"verify_{uid}"),
               types.InlineKeyboardButton("❌ REJECT", callback_data=f"deny_{uid}"))
    
    bot.forward_message(admin_id, uid, message.message_id)
    bot.send_message(admin_id, f"🔔 নতুন রিকোয়েস্ট!\nইউজার আইডি: {uid}\nনাম্বার: {num}", reply_markup=markup)
    bot.send_message(uid, "⌛ আপনার তথ্য জমা হয়েছে। এডমিনের অনুমোদনের অপেক্ষা করুন।")

# --- মেইন মেনু ---
def main_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    buttons = ["👤 MY ACCOUNT", "📊 LIVE RATE", "🪙 SELL COIN", "📂 Sell Account", 
               "💸 WITHDRAW", "🔗 Refer", "🎁 Gift Code", "👨‍💻 Developer Info"]
    markup.add(*[types.KeyboardButton(b) for b in buttons])
    bot.send_message(message.chat.id, "🏠 মেইন মেনু", reply_markup=markup)

# --- বাটন হ্যান্ডলিং ---
@bot.message_handler(func=lambda m: True)
def handle_text(message):
    uid = message.chat.id
    if not users.get(uid, {}).get('verified'): return

    if message.text == "👤 MY ACCOUNT":
        u = users[uid]
        bot.send_message(uid, f"👤 **ACCOUNT INFO**\n\n🆔 ID: {uid}\n💰 Balance: {u['balance']} TK\n💳 Total Withdraw: {u['withdraw']} TK")

    elif message.text == "📊 LIVE RATE":
        rate = ("📊 **LIVE RATES**\n\n"
                "🔹 Niva Coin: 5.70 TK (1000)\n"
                "🔹 NS Coin: 17.00 TK (OFF ❌)\n"
                "🔹 Top Coin: 12.00 TK\n"
                "🔹 Instagram: 2.40 TK")
        bot.send_message(uid, rate)

    elif message.text == "🪙 SELL COIN":
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("NIVA COIN", callback_data="sell_niva"),
                   types.InlineKeyboardButton("NS COIN (OFF)", callback_data="sell_off"),
                   types.InlineKeyboardButton("TOP COIN", callback_data="sell_top"))
        bot.send_message(uid, "কোন কয়েন সেল করতে চান?", reply_markup=markup)

    elif message.text == "🔗 Refer":
        link = f"https://t.me/{(bot.get_me()).username}?start={uid}"
        bot.send_message(uid, f"🔗 আপনার রেফার লিংক:\n{link}\n\nপ্রতিটি সফল রেফারেল (অ্যাকাউন্ট একটিভ করলে) পাবেন ৫ টাকা বোনাস!")

    elif message.text == "👨‍💻 Developer Info":
        dev = ("👨‍💻 **DEVELOPER INFO**\n\n"
               "NAME: SABBIR RAHMAN\n"
               "TELEGRAM: @developereh\n"
               "G-MAIL: sabbirdeveloperexpert2009@gmail.com")
        bot.send_message(uid, dev)

# --- কলব্যাক হ্যান্ডলার (অ্যাডমিন এবং ইউজার) ---
@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    uid = call.message.chat.id
    
    # অ্যাডমিন ভেরিফিকেশন
    if call.data.startswith("verify_"):
        target_id = int(call.data.split("_")[1])
        users[target_id]['verified'] = True
        bot.send_message(target_id, "✅ অভিনন্দন! আপনার অ্যাকাউন্ট একটিভ করা হয়েছে।")
        bot.answer_callback_query(call.id, "Approved!")
        
    elif call.data.startswith("deny_"):
        target_id = int(call.data.split("_")[1])
        bot.send_message(target_id, "❌ আপনার পেমেন্ট তথ্য ভুল। সঠিক তথ্য দিয়ে আবার পেমেন্ট করুন।")
        bot.answer_callback_query(call.id, "Rejected!")

    # কয়েন সেল অফ মেসেজ
    elif call.data == "sell_off":
        bot.answer_callback_query(call.id, "❌ এই কয়েনটি এখন অফ আছে।", show_alert=True)

# --- রান বট ---
print("Bot is running...")
bot.infinity_polling()
