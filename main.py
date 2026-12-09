import telebot, os
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import yt_dlp

TOKEN = "8967069896:AAG-wT2YEuyoEx-gCgS8zuaMEchazk6zxeM"
bot = telebot.TeleBot(TOKEN)

def main_menu():
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("عمرو دياب 🔥", callback_data="cat_amr"),
        InlineKeyboardButton("مهرجانات 🎧", callback_data="cat_mahr"),
        InlineKeyboardButton("تامر حسني ❤️", callback_data="cat_tamer"),
        InlineKeyboardButton("شعبي 💃", callback_data="cat_shaabi"),
        InlineKeyboardButton("راب 🎤", callback_data="cat_rap"),
        InlineKeyboardButton("قديم 🎻", callback_data="cat_old"),
    )
    markup.add(InlineKeyboardButton("🔍 ابحث بنفسك - اكتب اسم الاغنية", switch_inline_query_current_chat=""))
    return markup

SONGS = {
    "cat_amr": ["تملي معاك - عمرو دياب", "معاك برتاح - عمرو دياب", "يا انا يا لا - عمرو دياب", "نور العين - عمرو دياب"],
    "cat_mahr": ["بنت الجيران - حسن شاكوش", "عود البطل - حسن شاكوش", "مهرجان اخواتي - حمو بيكا"],
    "cat_tamer": ["عيش بشوقك - تامر حسني", "يا بنت الايه - تامر حسني"],
    "cat_shaabi": ["عدوية - احمد عدوية", "يا بتاع النعناع"],
    "cat_rap": ["البخت - ويجز", "غابة - مروان بابلو"],
    "cat_old": ["الف ليلة - ام كلثوم", "قارئة الفنجان - عبد الحليم"],
}

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "اهلا بيك في Mado Music 🎵\nاختار القسم ودوس على الاغنية وهتوصلك MP3:", reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: call.data.startswith("cat_"))
def show(call):
    markup = InlineKeyboardMarkup(row_width=1)
    for s in SONGS.get(call.data, []):
        markup.add(InlineKeyboardButton(f"🎵 {s}", callback_data=f"play_{s}"))
    markup.add(InlineKeyboardButton("⬅️ رجوع", callback_data="back"))
    bot.edit_message_text("اختار اغنية:", call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "back")
def back(call):
    bot.edit_message_text("اختار القسم:", call.message.chat.id, call.message.message_id, reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: call.data.startswith("play_"))
def play(call):
    song = call.data.replace("play_", "")
    msg = bot.send_message(call.message.chat.id, f"⏳ بننزل {song} ... استنى ثواني")
    try:
        # دي الحتة اللي بتنزل الاغنية MP3
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}],
            'outtmpl': 'song.%(ext)s',
            'noplaylist': True,
            'quiet': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([f"ytsearch1:{song}"])
        
        # ابعت الملف MP3
        with open("song.mp3", "rb") as audio:
            bot.send_audio(call.message.chat.id, audio, title=song, performer="Mado Music")
        bot.delete_message(call.message.chat.id, msg.message_id)
        os.remove("song.mp3")
    except Exception as e:
        bot.send_message(call.message.chat.id, "حصل مشكلة في التحميل، جرب اغنية تانية")

# لو حد كتب اسم اغنية بنفسه
@bot.message_handler(func=lambda m: True)
def search(message):
    if message.text.startswith("/"):
        return
    bot.send_message(message.chat.id, f"⏳ بننزل {message.text} ...")
    # نفس فكرة التحميل هنا
    try:
        ydl_opts = {'format': 'bestaudio/best', 'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}], 'outtmpl': 'song.%(ext)s', 'noplaylist': True, 'quiet': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([f"ytsearch1:{message.text}"])
        with open("song.mp3", "rb") as audio:
            bot.send_audio(message.chat.id, audio, title=message.text)
        os.remove("song.mp3")
    except:
        bot.send_message(message.chat.id, "مش لاقي الاغنية دي، جرب اسم تاني")

print("شغال...")
bot.infinity_polling()
