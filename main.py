from weather_api import WeatherAPI
from weather_data import WeatherData
from gui import WeatherGUI

API_KEY = "dfd80353f35ccb612fb08b0c92336c48"

weather_api = WeatherAPI(API_KEY)
weather_data = WeatherData()
app = WeatherGUI(weather_api, weather_data)
app.run()
