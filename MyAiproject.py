import telebot
from sklearn.linear_model import LinearRegression
import numpy as np
import os
from dotenv import load_dotenv

load_dotenv()  # .env faylni o'qiydi

API_TOKEN = os.getenv("TOKEN")

# Tokeningizni joyiga qo'ying

bot = telebot.TeleBot(API_TOKEN)

# 1. AI Modelini o'qitish (Maydon va Xonalar soni)
# [Maydon, Xonalar]
X = np.array([[40, 1], [50, 2], [60, 2], [80, 3], [100, 3], [120, 4], [150, 5]])
# Narxlar ($)
y = np.array([25000, 32000, 42000, 58000, 72000, 88000, 110000])

model = LinearRegression().fit(X, y)

# Foydalanuvchi ma'lumotlarini vaqtinchalik saqlash
user_data = {}

@bot.message_handler(commands=['start', 'help'])
def start(message):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("💰 Narxni hisoblash", "📍 Hududlar narxi", "📊 Statistika")
    bot.send_message(message.chat.id, "Xush kelibsiz! Kerakli bo'limni tanlang:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "💰 Narxni hisoblash")
def ask_area(message):
    bot.send_message(message.chat.id, "Uyning umumiy maydonini kiriting (m2):")
    bot.register_next_step_handler(message, get_area)

def get_area(message):
    try:
        area = float(message.text)
        user_data[message.chat.id] = {'area': area}
        bot.send_message(message.chat.id, "Xonalar sonini kiriting:")
        bot.register_next_step_handler(message, get_rooms)
    except:
        bot.reply_to(message, "Xato! Faqat son kiriting. Qayta urinib ko'ring:")
        bot.register_next_step_handler(message, get_area)

def get_rooms(message):
    try:
        rooms = int(message.text)
        area = user_data[message.chat.id]['area']
        
        # AI orqali bashorat qilish
        prediction = model.predict([[area, rooms]])[0]
        
        javob = (f"🏠 **Sizning so'rovingiz:**\n"
                 f"📏 Maydon: {area} m2\n"
                 f"🚪 Xonalar: {rooms}\n\n"
                 f"🤖 **AI bashorati:**\n"
                 f"💰 Taxminiy narx: {prediction:,.0f} $")
        
        bot.send_message(message.chat.id, javob, parse_mode="Markdown")
    except:
        bot.reply_to(message, "Xato! Xonalar sonini butun son shaklida kiriting:")
        bot.register_next_step_handler(message, get_rooms)

@bot.message_handler(func=lambda m: m.text == "📍 Hududlar narxi")
def regions(message):
    text = ("📍 **Toshkent shahri bo'yicha o'rtacha m2 narxlari:**\n\n"
            "🏙 Mirobod: 1200$\n"
            "🌳 Chilonzor: 900$\n"
            "🏢 Yunusobod: 950$\n"
            "🏠 Sergeli: 750$")
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

@bot.message_handler(func=lambda m: m.text == "📊 Statistika")
def stats(message):
    bot.send_message(message.chat.id, "📈 Oxirgi 6 oy ichida ko'chmas mulk bozori 12% ga o'sdi.")

print("Bot ishga tushdi!")
bot.infinity_polling()