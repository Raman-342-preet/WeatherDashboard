import json
import os

class WeatherData:
    def __init__(self, favorites_file="favorites.json"):
        self.favorites_file = favorites_file
        self.favorites = self.load_favorites()

    def load_favorites(self):
        if os.path.exists(self.favorites_file):
            with open(self.favorites_file, "r") as f:
                return json.load(f)
        return []

    def save_favorites(self):
        with open(self.favorites_file, "w") as f:
            json.dump(self.favorites, f)

    def add_favorite(self, city):
        if city not in self.favorites:
            self.favorites.append(city)
            self.save_favorites()

    def remove_favorite(self, city):
        if city in self.favorites:
            self.favorites.remove(city)
            self.save_favorites()
