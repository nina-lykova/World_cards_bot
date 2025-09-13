import telebot
from config import *
from logic import *
import os
from telebot import types


bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def handle_start(message):
    bot.send_message(message.chat.id, "Привет! Я бот, который может показывать города на карте. Напиши /help для списка команд.")

@bot.message_handler(commands=['help'])
def handle_help(message):
    bot.send_message(message.chat.id, """Доступные команды:  
    /show_city - Показывает город на карте
    /remember_city - Сохраняет город
    /show_my_cities - Показывает все ваши сохраненные города""")
    # Допиши команды бота


@bot.message_handler(commands=['show_city'])
def handle_show_city(message):
    city_name = " ".join(message.text.split()[1:])
    #  Inline кнопки для выбора цвета
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Red", callback_data=f'color:red:{city_name}'))
    markup.add(types.InlineKeyboardButton("Blue", callback_data=f'color:blue:{city_name}'))
    markup.add(types.InlineKeyboardButton("Green", callback_data=f'color:green:{city_name}'))
    bot.send_message(message.chat.id, "Выберите цвет маркера:", reply_markup=markup)

# Обработчик callback query (нажатий на кнопки)
@bot.callback_query_handler(func=lambda call: call.data.startswith('color:'))
def handle_color_choice(call):
    data = call.data.split(':')
    color = data[1]
    city_name = data[2]
    chat_id = call.message.chat.id

    coordinates = manager.get_coordinates(city_name)
    if coordinates:
        img_path = manager.create_grapf(f'{city_name}_{color}.png', [city_name], marker_color=color)
        with open(img_path, 'rb') as photo:
            bot.send_photo(chat_id, photo)
        os.remove(img_path)
    else:
        bot.send_message(chat_id, 'Я не знаю этот город.')

    bot.edit_message_reply_markup(chat_id=chat_id, message_id=call.message.message_id)  #Удаляем кнопки


@bot.message_handler(commands=['remember_city'])
def handle_remember_city(message):
    user_id = message.chat.id
    city_name = message.text.split()[-1]
    if manager.add_city(user_id, city_name):
        bot.send_message(message.chat.id, f'Город {city_name} успешно сохранен!')
    else:
        bot.send_message(message.chat.id, 'Такого города я не знаю. Убедись, что он написан на английском!')

@bot.message_handler(commands=['show_my_cities'])
def handle_show_visited_cities(message):
    user_id = message.chat.id 
    cities = manager.select_cities(user_id)

    if cities:
        img_path = manager.create_grapf(f'my_cities_{user_id}.png', cities)
        with open(img_path, 'rb') as photo:
            bot.send_photo(message.chat.id, photo)
        os.remove(img_path) # Удаляем файл после отправки
    else:
        bot.send_message(message.chat.id, "Вы еще не добавили ни одного города. Используйте /remember_city")

if __name__=="__main__":
    manager = DB_Map(DATABASE)
    bot.polling()
