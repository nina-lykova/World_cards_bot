import sqlite3
from config import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

class DB_Map():

    def __init__(self, database):
        self.database = database
        self.conn = sqlite3.connect(self.database, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_cities_table()  
        self.create_user_table() 

    def create_cities_table(self):
        """Creates the cities table if it doesn't exist."""
        try:
            self.cursor.execute('''CREATE TABLE IF NOT EXISTS cities (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                city TEXT,
                                lat REAL,
                                lng REAL
                            )''')
            # Insert some sample cities (optional, but helpful for testing)
            self.cursor.execute("INSERT INTO cities (city, lat, lng) VALUES (?, ?, ?)", ('Москва', 55.75, 37.61))
            self.cursor.execute("INSERT INTO cities (city, lat, lng) VALUES (?, ?, ?)", ('Лондон', 51.50, 0.12))
            self.cursor.execute("INSERT INTO cities (city, lat, lng) VALUES (?, ?, ?)", ('Нью-Йорк', 40.71, -74.00))
            self.cursor.execute("INSERT INTO cities (city, lat, lng) VALUES (?, ?, ?)", ('Токио', 35.68, 139.69))
            self.conn.commit()
            print("Cities table created/verified successfully.")
        except Exception as e:
                print(f"Error creating cities table: {e}")

    def create_user_table(self):
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS users_cities (
                                user_id INTEGER,
                                city_id INTEGER,
                                FOREIGN KEY(city_id) REFERENCES cities(id)
                            )''')
        self.conn.commit()


    def add_city(self,user_id, city_name ):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM cities WHERE city=?", (city_name,))
            city_data = cursor.fetchone()
            if city_data:
                city_id = city_data[0]  
                conn.execute('INSERT INTO users_cities VALUES (?, ?)', (user_id, city_id))
                conn.commit()
                return 1
            else:
                return 0

            
    def select_cities(self, user_id):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT cities.city 
                            FROM users_cities  
                            JOIN cities ON users_cities.city_id = cities.id
                            WHERE users_cities.user_id = ?''', (user_id,))

            cities = [row[0] for row in cursor.fetchall()]
            return cities


    def get_coordinates(self, city_name):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT lat, lng
                            FROM cities  
                            WHERE city = ?''', (city_name,))
            coordinates = cursor.fetchone()
            return coordinates

    def create_grapf(self, path, cities, marker_color='red'):
        try:
            self.conn = sqlite3.connect(self.database, check_same_thread=False)
            self.cursor = self.conn.cursor()
            fig = plt.figure(figsize=(12, 6))
            ax = fig.add_subplot(1, 1, 1, projection=ccrs.PlateCarree())

            # Добавляем заливку континентов и океанов
            ax.add_feature(cfeature.LAND, facecolor='lightgreen')
            ax.add_feature(cfeature.OCEAN, facecolor='lightblue')
            ax.add_feature(cfeature.COASTLINE)  # Добавляем береговую линию
            ax.add_feature(cfeature.BORDERS, linestyle=':')   # Границы стран

            # Настраиваем отображение карты (можно настроить по своему вкусу)
            ax.set_global()
            #ax.stock_img() # Убрано, так как мешает заливке
            #ax.coastlines()  # Убрано, есть в add_feature

            # Добавляем города на карту
            for city in cities:
                coordinates = self.get_coordinates(city)
                if coordinates:
                    lat, lng = coordinates
                    ax.plot(lng, lat, markersize=4, marker='o', color=marker_color, transform=ccrs.PlateCarree())
                    ax.text(lng + 2, lat + 2, city, transform=ccrs.PlateCarree())

            # Добавляем реки (пример географического объекта)
            ax.add_feature(cfeature.RIVERS)


            plt.savefig(path)
            plt.close(fig)
            return path
        except Exception as e:
            print(f'Error in create_grapf: {e}')
            return None
        finally:
            if self.conn:
                self.conn.close()
        
    def draw_distance(self, city1, city2):
        pass


if __name__=="__main__":
    
    m = DB_Map(DATABASE)
    m.create_user_table()
