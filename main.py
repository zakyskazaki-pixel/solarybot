from db_def import db_command
import telebot
from telebot import types
import sqlite3
from config import token

result = None

bot = telebot.TeleBot(token)

#Crate db and welcome message
@bot.message_handler(commands=['start'])
def start_message(message):
    # Creating db and table if not exists
    conn = sqlite3.connect('solary.db')
    c = conn.cursor()
    #In future I need to learn how to make diferent tables for different users, now there is a table just for me
    c.execute('''
    CREATE TABLE IF NOT EXISTS finances (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE NOT NULL DEFAULT CURRENT_DATE,
    value FLOAT(100,2) NOT NULL,
    desc TEXT NOT NULL
    )''')
    conn.commit()
    c.close()
    conn.close()
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Відкрити головне меню", callback_data="main_menu"))
    bot.send_message(message.chat.id, "Привіт. Я бот, що допоможе тобі з розрахунками ЗП.\nДля продовження роботи використай кнопку головного меню.", reply_markup=markup)


#Func for mein menu
@bot.message_handler(func=lambda message: True)
def main_menu(message):
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton("Переглянути", callback_data="review")
    btn2 = types.InlineKeyboardButton("Редагувати", callback_data="edit")
    btn3 = types.InlineKeyboardButton("Додати", callback_data="add")
    markup.row(btn1, btn2)
    markup.row(btn3)
    bot.send_message(message.chat.id, "Щож, розпочнімо роботу.\nЩо саме ти хочеш зробити зі своїми записами?", reply_markup=markup)

#Func for review menu
@bot.message_handler(func=lambda message: True)
def review_menu(message):
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton("Переглянути всі записи", callback_data="review_all")
    btn2 = types.InlineKeyboardButton("Переглянути записи за датою", callback_data="review_date")
    btn3 = types.InlineKeyboardButton("Переглянути записи за сумою", callback_data="review_value")
    markup.row(btn1, btn2)
    markup.row(btn3)
    bot.send_message(message.chat.id, "За якими параметрами шукати запис?", reply_markup=markup)

#Func for review all elements
@bot.message_handler(func=lambda message: True)
def review_all(message):
    result = db_command("SELECT * FROM finances")
    for i in result:
        bot.send_message(message.chat.id, f"Дата: {i[1]}\nСума: {i[2]}\nОпис: {i[3]}")

#Func to review from date
@bot.message_handler(func=lambda message: True)
def review_date(message):
    bot.send_message(message.chat.id, "Введи дату запису у форматі рррр-мм-дд")
    date = message.text
    result = db_command("SELECT * FROM finances WHERE date = ?", (date,))
    for i in result:
        bot.send_message(message.chat.id, f"Дата: {i[1]}\nСума: {i[2]}\nОпис: {i[3]}")
       

#Func to review from value
@bot.message_handler(func=lambda message: True)
def review_value(message):
    bot.send_message(message.chat.id, "Введи суму запису у вигляді дробу, наприклад 1000.00")
    bot.register_next_step_handler(message.chat.id, reval_proc(message))

@bot.message_handler(func=lambda message: True)
def reval_proc(message):
    value = float(message.text)
    result = db_command("SELECT * FROM finances WHERE value = ?", (value,))
    for i in result:
        bot.send_message(message.chat.id, f"Дата: {i[1]}\nСума: {i[2]}\nОпис: {i[3]}")


    

#Func for edit menu
@bot.message_handler(func=lambda message: True)
def edit_menu(message):
    bot.send_message(message.chat.id, "Введи дату запису, який ти хочеш редагувати у форматі рррр-мм-дд")
    data = message.text

#Func for add menu
@bot.message_handler(func=lambda message: True)
def add_menu(message):
    bot.send_message(message.chat.id, "Введи дату, суму та опис запису.\nПриклад: 2023-10-01, 1000.00, Зарплата")
    bot.register_next_step_handler(message, proc_add)

@bot.message_handler(func=lambda message: True)
def proc_add(message):
    data = message.text.split(", ")
    if len(data) != 3:
        bot.send_message(message.chat.id, "Невірний формат. Спробуй ще раз.")
        return
    date, value, desc = data
    db_command("INSERT INTO finances (date, value, desc) VALUES (?, ?, ?)", (date, value, desc))
    bot.send_message(message.chat.id, "Запис додано успішно.\nБажаєте перейти до основного меню?")

#Proccesing menu buttpons
@bot.callback_query_handler(func=lambda call: True)
def mainmenu_buttons(call):
    if call.data == "review":
        review_menu(call.message)
    elif call.data == "edit":
        edit_menu(call.message)
    elif call.data == "add":
        add_menu(call.message)
    elif call.data == "review_all":
        review_all(call.message)
    elif call.data == "review_date":
        review_date(call.message)
    elif call.data == "review_value":
        review_value(call.message)
    elif call.data == "main_menu":
        main_menu(call.message)

bot.infinity_polling()