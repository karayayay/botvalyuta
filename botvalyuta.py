import telebot
import requests

bot = telebot.TeleBot("8150589266:AAEFKOWwIUTCMwbRW23tqxG2gl77J5G1jd0")
user_currency = {}

# Стартовое меню
@bot.message_handler(commands=["start"])
def start(message):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = telebot.types.KeyboardButton("Конвертер валют")
    markup.add(btn1)
    bot.send_message(
        message.chat.id,
        "Привет! Это Бот-конвертер. Вы можете рассчитать конвертацию разных валют в UZS (согласно курсам ЦБ Узбекистана).",
        reply_markup=markup)

# Выбор валюты
@bot.message_handler(func=lambda message: message.text == "Конвертер валют")
def choose_currency(message):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    currencies = ["USD", "RUB", "EUR", "KZT", "TRY"]
    for cur in currencies:
        markup.add(telebot.types.KeyboardButton(cur))
    bot.send_message(message.chat.id, "Выберите валюту:", reply_markup=markup)

# Устанавливаем выбранную валюту
@bot.message_handler(func=lambda message: message.text in ["USD", "RUB", "EUR", "KZT", "TRY"])
def set_currency(message):
    user_currency[message.chat.id] = message.text
    bot.send_message(message.chat.id, f"Введите сумму в {message.text}, которую нужно сконвертировать в UZS:")

# Конвертация
@bot.message_handler(func=lambda message: message.chat.id in user_currency)
def convert_currency(message):
    text = message.text.strip().replace(",", ".")
    try:
        amount = float(text)
    except ValueError:
        bot.send_message(message.chat.id, "Пожалуйста, введите корректное число!")
        return

    currency = user_currency[message.chat.id]

    # Берем курс с сайта ЦБ
    url = "https://cbu.uz/ru/arkhiv-kursov-valyut/json/"
    response = requests.get(url)
    data = response.json()

    rate = None
    for item in data:
        if item["Ccy"] == currency:
            rate = float(item["Rate"])
            break

    if rate is None:
        bot.send_message(message.chat.id, "Не удалось найти курс для выбранной валюты.")
        del user_currency[message.chat.id]
        return

    result = amount * rate
    bot.send_message(message.chat.id, f"{amount} {currency} ≈ {round(result, 2)} UZS (по курсу ЦБ)")
    del user_currency[message.chat.id]

bot.polling(none_stop=True)