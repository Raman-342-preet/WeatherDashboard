from weather_api import WeatherAPI

API_KEY = "dfd80353f35ccb612fb08b0c92336c48"  # your real key
api = WeatherAPI(API_KEY)

city = "Kolkata"
data = api.get_current_weather(city)
print(data)
