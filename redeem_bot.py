# pip install python-telegram-bot==13.7
import random, string, threading, time
from telegram import Update
from telegram.ext import Updater, MessageHandler, CommandHandler, Filters, CallbackContext

TOKEN = "7907124002:AAFUzWzAoQGEE4iFpcvSe14aFBsRETCyOko"
CHANNEL_USERNAME = "@may00976"
CHANNEL_LINK = "https://t.me/may00976"

media_store = {}

def generate_code(length=5):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def start(update: Update, context: CallbackContext):
    update.message.reply_text("မင်္ဂလာပါ! ဓာတ်ပုံ သို့မဟုတ် ဗီဒီယို ပေးပို့ပါ။")

def handle_media(update: Update, context: CallbackContext):
    file_id = None
    if update.message.photo:
        file_id = update.message.photo[-1].file_id
    elif update.message.video:
        file_id = update.message.video.file_id
    else:
        update.message.reply_text("ဓာတ်ပုံ (သို့) ဗီဒီယို ပေးပါ။")
        return

    code = generate_code()
    media_store[code] = file_id
    update.message.reply_text(
        f"✅ သင့် redeem code က {code} ဖြစ်ပါတယ်။\n"
        f"တစ်ခြားသူတွေက /redeem {code} လို့ရိုက်ပြီး ကြည့်နိုင်ပါတယ်။"
    )

def check_channel_joined(user_id, bot):
    """user က channel join ဖြစ်/မဖြစ် စစ်တယ်"""
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception as e:
        print("❌ Channel check error:", e)
        return False

def delete_message_later(bot, chat_id, message_id, delay=180):
    """ကြည့်ထားတဲ့ message ကို ၃ မိနစ်အကြာ auto delete"""
    time.sleep(delay)
    try:
        bot.delete_message(chat_id=chat_id, message_id=message_id)
        print(f"🗑 Message {message_id} deleted after {delay} sec.")
    except Exception as e:
        print("Delete error:", e)

def redeem(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    bot = context.bot

    # Channel join check
    if not check_channel_joined(user_id, bot):
        update.message.reply_text(
            f"❌ သင် {CHANNEL_LINK} ကို join မဖြစ်သေးပါ။\n"
            "Join လုပ်ပြီးမှ /redeem CODE အသုံးပြုနိုင်ပါမယ်။"
        )
        return

    if len(context.args) != 1:
        update.message.reply_text("သုံးပုံမှန် /redeem CODE လို့ ရိုက်ပါ။")
        return

    code = context.args[0].strip().upper()
    if code not in media_store:
        update.message.reply_text("❌ Redeem code မရှိပါ။")
        return

    file_id = media_store[code]

    try:
        msg = update.message.reply_photo(file_id)
    except:
        try:
            msg = update.message.reply_video(file_id)
        except:
            update.message.reply_text("⚠️ File ပြန်ပေးလို့ မရပါ။")
            return

    # ကြည့်နေတဲ့ message ကို ၃ မိနစ်အကြာ auto delete
    threading.Thread(
        target=delete_message_later,
        args=(bot, update.effective_chat.id, msg.message_id, 180),
        daemon=True
    ).start()

def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("redeem", redeem))
    dp.add_handler(MessageHandler(Filters.photo | Filters.video, handle_media))
    updater.start_polling()
    print("✅ Bot is running...")
    updater.idle()

if __name__ == "__main__":
    main()