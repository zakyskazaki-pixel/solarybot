import telebot
import sqlite3

def db_command(command, params=None):
    conn = sqlite3.connect('solary.db')
    c = conn.cursor()
    if params:
        c.execute(command, params)
    else:
        c.execute(command)
    conn.commit()
    result = c.fetchall()   
    c.close()
    conn.close()
    return result
    