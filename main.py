from email import message
from db_def import db_command
import telebot
from telebot import types
import sqlite3
from token import token

bot = telebot.TeleBot(token)

#Crate db and welcome message
@bot.message_handler(commands=['start'])
def start_message(message):
    # Creating db and table if not exists
    conn = sqlite3.connect('solary.db')
    c = conn.cursor()
    c.execute('''
    CREATE TABLE IF NOT EXISTS finances (
    id INT PRIMARY KEY AUTOINCREMENT,
    date DATE NOT NULL DEFAULT CURRENT_DATE,
    value FLOAT(100,2) NOT NULL,
    desc TEXT NOT NULL
    )''')
    conn.commit()
    c.close()
    conn.close()
    # Sending welcome message and adding button with link to Main menu
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Menu", callback_data="menu"))
    bot.send_message(message.chat.id, "Привіт!! Я зарплатнийбот з моєю допомогою ти можеш розраховувати свою зарплатню, зберігати її в базі данних, а також в будь який час діставати інформацію про свою ЗП.", reply_markup=markup)

#Proccesing main menu button
@bot.callback_query_handler(func=lambda call: True)
def callback_start(call):
    if call.data== "menu":
       main_menu()


#Func for mein menu
@bot.message_handler(message)
def main_menu(message):
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton("Переглянути", callback_data="review")
    btn2 = types.InlineKeyboardButton("Редагувати", callback_data="edit")
    btn3 = types.InlineKeyboardButton("Додати", callback_data="add")
    markup.row(btn1, btn2)
    bot.send_message(message.chat.id, "Щож, розпочнімо роботу.\nЩо саме ти хочеш зробити зі своїми записами?")

#Func for review menu
@bot.message_handler(message)
def review_menu(message):
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton("Переглянути всі записи", callback_data="review_all")
    btn2 = types.InlineKeyboardButton("Переглянути записи за датою", callback_data="review_date")
    btn3 = types.InlineKeyboardButton("Переглянути записи за сумою", callback_data="review_value")
    markup.row(btn1, btn2)
    bot.send_message(message.chat.id, "За якими параметрами шукати запис?", reply_markup=markup)

#Func for edit menu
@bot.message_handler(message)
def edit_menu(message):
    bot.send_message(message.chat.id, "Введи дату запису, який ти хочеш редагувати у форматі рррр-мм-дд")
    data = message.text
    

#Proccesing menu buttpons
@bot.callback_query_handler()
def mainmenu_buttons(call):
    if call.data == "review":
        bot.send_message(message.chat.id, "This is your data")



bot.infinity_polling()