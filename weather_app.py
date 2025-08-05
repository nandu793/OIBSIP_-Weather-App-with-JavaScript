import tkinter as tk
from tkinter import messagebox, ttk
import requests
from PIL import Image, ImageTk
from io import BytesIO
import datetime

# 🔑 Replace with your actual OpenWeatherMap API key
API_KEY = "856de12fab8298173d746b431a660477"

def get_coordinates(city):
    geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={city}&limit=1&appid={API_KEY}"
    res = requests.get(geo_url)
    print("Geo API response:", res.text)  # ✅ Debug line
    if res.status_code == 200 and res.json():
        data = res.json()[0]
        return data['lat'], data['lon']
    else:
        messagebox.showerror("Error", "City not found")
        return None, None

def get_weather_data(city):
    lat, lon = get_coordinates(city)
    if lat is not None:
        one_call_url = f"https://api.openweathermap.org/data/2.5/onecall?lat={lat}&lon={lon}&exclude=minutely,alerts&units=metric&appid={API_KEY}"
        res = requests.get(one_call_url)
        if res.status_code == 200:
            data = res.json()
            display_weather(city, data)
        else:
            messagebox.showerror("Error", "Weather data unavailable")

def display_weather(city, data):
    current = data['current']
    weather_main = current['weather'][0]['main']
    temp = current['temp']
    wind = current['wind_speed']
    icon_code = current['weather'][0]['icon']

    # Load icon
    icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
    icon_img = Image.open(BytesIO(requests.get(icon_url).content))
    icon_photo = ImageTk.PhotoImage(icon_img)
    weather_icon.config(image=icon_photo)
    weather_icon.image = icon_photo

    # Current weather
    weather_summary.set(f"{city}\n{weather_main}\nTemp: {temp}°C\nWind: {wind} m/s")

    # Hourly forecast (next 12 hours)
    hourly_tree.delete(*hourly_tree.get_children())
    for hour in data['hourly'][:12]:
        time = datetime.datetime.fromtimestamp(hour['dt']).strftime('%I %p')
        temp = hour['temp']
        wind = hour['wind_speed']
        desc = hour['weather'][0]['description'].title()
        hourly_tree.insert("", "end", values=(time, f"{temp}°C", f"{wind} m/s", desc))

    # Daily forecast (next 7 days)
    daily_tree.delete(*daily_tree.get_children())
    for day in data['daily'][:7]:
        date = datetime.datetime.fromtimestamp(day['dt']).strftime('%a, %d %b')
        min_temp = day['temp']['min']
        max_temp = day['temp']['max']
        wind = day['wind_speed']
        desc = day['weather'][0]['description'].title()
        daily_tree.insert("", "end", values=(date, f"{min_temp}-{max_temp}°C", f"{wind} m/s", desc))

def search_city():
    city = city_entry.get()
    if city:
        get_weather_data(city)
    else:
        messagebox.showwarning("Input Needed", "Please enter a city name")

# GUI Setup
root = tk.Tk()
root.title("Weather App - Current, Hourly & 7-Day")
root.geometry("600x700")
root.resizable(False, False)

tk.Label(root, text="Enter City:", font=("Arial", 12)).pack(pady=5)
city_entry = tk.Entry(root, font=("Arial", 14), justify='center')
city_entry.pack()

tk.Button(root, text="Get Weather", command=search_city).pack(pady=5)

weather_icon = tk.Label(root)
weather_icon.pack()

weather_summary = tk.StringVar()
tk.Label(root, textvariable=weather_summary, font=("Arial", 12), justify='center').pack(pady=5)

# Hourly Forecast Table
tk.Label(root, text="Hourly Forecast (Next 12 hours)", font=("Arial", 12, "bold")).pack()
hourly_tree = ttk.Treeview(root, columns=("Time", "Temp", "Wind", "Condition"), show='headings')
for col in hourly_tree['columns']:
    hourly_tree.heading(col, text=col)
hourly_tree.pack(pady=5)

# Daily Forecast Table
tk.Label(root, text="7-Day Forecast", font=("Arial", 12, "bold")).pack()
daily_tree = ttk.Treeview(root, columns=("Date", "Temp Range", "Wind", "Condition"), show='headings')
for col in daily_tree['columns']:
    daily_tree.heading(col, text=col)
daily_tree.pack(pady=5)

root.mainloop()
