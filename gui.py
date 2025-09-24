import tkinter as tk
from tkinter import messagebox, ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from PIL import Image, ImageTk
import requests
from io import BytesIO

# Set matplotlib backend explicitly
plt.switch_backend('TkAgg')

class WeatherGUI:
    def __init__(self, weather_api, weather_data):
        self.api = weather_api
        self.data = weather_data
        self.root = tk.Tk()
        self.root.title("🌤️ Weather Dashboard")
        self.root.geometry("850x700")
        self.root.configure(bg="#0d1b2a")
        self.root.resizable(True, True)
        
        # Modern theme colors
        self.colors = {
            "primary": "#1e88e5",
            "secondary": "#1565c0",
            "accent": "#00e5ff",
            "background": "#0d1b2a",
            "card_bg": "#1b263b",
            "text_light": "#e0e1dd",
            "text_dark": "#0d1b2a",
            "success": "#4caf50",
            "warning": "#ff9800",
            "error": "#f44336"
        }
        
        self.setup_scrollable_ui()

    def setup_scrollable_ui(self):
        # Create main frame with scrollbar
        main_frame = tk.Frame(self.root, bg=self.colors["background"])
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create a canvas for scrolling
        canvas = tk.Canvas(main_frame, bg=self.colors["background"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors["background"])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True, padx=10)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mouse wheel to scroll
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        self.setup_ui_content(scrollable_frame)

    def setup_ui_content(self, parent):
        # Header with gradient effect
        header_frame = tk.Frame(parent, bg=self.colors["primary"], height=120)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        header_frame.pack_propagate(False)
        
        title = tk.Label(header_frame, text="🌤️ Weather Dashboard", 
                        font=("Arial", 28, "bold"), 
                        bg=self.colors["primary"], 
                        fg="white")
        title.pack(expand=True)
        
        subtitle = tk.Label(header_frame, text="Real-time weather information and forecasts", 
                           font=("Arial", 12), 
                           bg=self.colors["primary"], 
                           fg="white")
        subtitle.pack(pady=(0, 15))

        # Main container with padding
        main_container = tk.Frame(parent, bg=self.colors["background"])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Search Card
        search_card = tk.Frame(main_container, bg=self.colors["card_bg"], bd=0, 
                              relief="ridge", highlightbackground=self.colors["accent"],
                              highlightthickness=2, padx=20, pady=15)
        search_card.pack(fill=tk.X, pady=(0, 15))
        
        search_title = tk.Label(search_card, text="📍 Search City", 
                               font=("Arial", 16, "bold"), 
                               bg=self.colors["card_bg"], 
                               fg=self.colors["text_light"])
        search_title.pack(anchor="w", pady=(0, 10))

        # Search Frame with modern styling
        search_frame = tk.Frame(search_card, bg=self.colors["card_bg"])
        search_frame.pack(fill=tk.X)
        
        # Stylish entry field
        self.city_entry = tk.Entry(search_frame, width=30, font=("Arial", 14),
                                  bg="#2a3c5f", fg="white", insertbackground="white",
                                  relief="flat", bd=0, highlightthickness=2,
                                  highlightbackground=self.colors["accent"],
                                  highlightcolor=self.colors["accent"])
        self.city_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=8)
        self.city_entry.bind("<Return>", lambda e: self.show_weather())

        # Modern buttons with hover effects
        btn_style = {"font": ("Arial", 12, "bold"), "bd": 0, "cursor": "hand2",
                    "relief": "flat", "width": 12, "height": 1}
        
        self.get_weather_btn = tk.Button(search_frame, text="🌤️ Get Weather", 
                                        command=self.show_weather,
                                        bg=self.colors["primary"], fg="white",
                                        **btn_style)
        self.get_weather_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.chart_btn = tk.Button(search_frame, text="📊 Forecast", 
                                  command=self.show_forecast_chart,
                                  bg=self.colors["secondary"], fg="white",
                                  **btn_style)
        self.chart_btn.pack(side=tk.LEFT, padx=5)

        # Add hover effects
        self.setup_button_hover(self.get_weather_btn, self.colors["primary"], self.colors["accent"])
        self.setup_button_hover(self.chart_btn, self.colors["secondary"], self.colors["accent"])

        # Favorites Card
        favorites_card = tk.Frame(main_container, bg=self.colors["card_bg"], bd=0,
                                 relief="ridge", highlightbackground=self.colors["accent"],
                                 highlightthickness=2, padx=20, pady=15)
        favorites_card.pack(fill=tk.X, pady=(0, 15))
        
        favorites_title = tk.Label(favorites_card, text="⭐ Favorite Cities", 
                                  font=("Arial", 16, "bold"), 
                                  bg=self.colors["card_bg"], 
                                  fg=self.colors["text_light"])
        favorites_title.pack(anchor="w", pady=(0, 10))
        
        self.dropdown_frame = tk.Frame(favorites_card, bg=self.colors["card_bg"])
        self.dropdown_frame.pack(fill=tk.X)
        self.update_dropdown()

        # Weather Display Card
        self.weather_card = tk.Frame(main_container, bg=self.colors["card_bg"], bd=0,
                                    relief="ridge", highlightbackground=self.colors["accent"],
                                    highlightthickness=2, padx=25, pady=20)
        self.weather_card.pack(fill=tk.X, pady=(0, 15))
        
        # Initial weather display message
        self.weather_content = tk.Frame(self.weather_card, bg=self.colors["card_bg"])
        self.weather_content.pack(fill=tk.BOTH, expand=True)
        
        initial_msg = tk.Label(self.weather_content, text="🔍 Enter a city name to get weather information", 
                              font=("Arial", 14), bg=self.colors["card_bg"], 
                              fg=self.colors["text_light"], pady=50)
        initial_msg.pack(expand=True)

        # Chart Card - Made larger for better visibility
        chart_card = tk.Frame(main_container, bg=self.colors["card_bg"], bd=0,
                             relief="ridge", highlightbackground=self.colors["accent"],
                             highlightthickness=2, padx=20, pady=15)
        chart_card.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        chart_title = tk.Label(chart_card, text="📈 Temperature Forecast", 
                              font=("Arial", 16, "bold"), 
                              bg=self.colors["card_bg"], 
                              fg=self.colors["text_light"])
        chart_title.pack(anchor="w", pady=(0, 10))
        
        # Chart frame with fixed height
        self.chart_frame = tk.Frame(chart_card, bg=self.colors["card_bg"], height=400)
        self.chart_frame.pack(fill=tk.BOTH, expand=True)
        self.chart_frame.pack_propagate(False)

        # Initial chart message
        self.chart_message = tk.Label(self.chart_frame, text="📊 Click 'Forecast' to generate temperature chart", 
                                     font=("Arial", 12), bg=self.colors["card_bg"], 
                                     fg=self.colors["text_light"])
        self.chart_message.pack(expand=True)

        # Add some padding at the bottom for better scrolling
        bottom_padding = tk.Frame(parent, height=20, bg=self.colors["background"])
        bottom_padding.pack(fill=tk.X)
        bottom_padding.pack_propagate(False)

    def setup_button_hover(self, button, normal_color, hover_color):
        def on_enter(e):
            button.config(bg=hover_color)
        def on_leave(e):
            button.config(bg=normal_color)
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

    def show_weather(self):
        city = self.city_entry.get().strip()
        if not city:
            messagebox.showwarning("Input Error", "Please enter a city name")
            return

        # Show loading state
        self.show_loading_state()

        try:
            weather = self.api.get_current_weather(city)
            if weather and weather.get("main"):
                self.display_weather_data(weather)
                self.data.add_favorite(city)
                self.update_dropdown()
            else:
                messagebox.showerror("Error", "Could not fetch weather data.")
                self.show_default_state()
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.show_default_state()

    def show_loading_state(self):
        # Clear previous weather content
        for widget in self.weather_content.winfo_children():
            widget.destroy()
        
        loading_label = tk.Label(self.weather_content, text="⏳ Loading weather data...", 
                                font=("Arial", 14), bg=self.colors["card_bg"], 
                                fg=self.colors["accent"])
        loading_label.pack(expand=True, pady=50)

    def show_default_state(self):
        for widget in self.weather_content.winfo_children():
            widget.destroy()
        
        default_msg = tk.Label(self.weather_content, text="🔍 Enter a city name to get weather information", 
                              font=("Arial", 14), bg=self.colors["card_bg"], 
                              fg=self.colors["text_light"], pady=50)
        default_msg.pack(expand=True)

    def display_weather_data(self, weather):
        # Clear previous weather content
        for widget in self.weather_content.winfo_children():
            widget.destroy()

        # Main weather info
        main_frame = tk.Frame(self.weather_content, bg=self.colors["card_bg"])
        main_frame.pack(fill=tk.X, pady=10)

        # City and temperature
        city_temp_frame = tk.Frame(main_frame, bg=self.colors["card_bg"])
        city_temp_frame.pack(fill=tk.X)
        
        city_label = tk.Label(city_temp_frame, text=f"🏙️ {weather['name']}", 
                             font=("Arial", 24, "bold"), bg=self.colors["card_bg"], 
                             fg=self.colors["text_light"])
        city_label.pack(side=tk.LEFT)

        temp_label = tk.Label(city_temp_frame, text=f"{weather['main']['temp']}°C", 
                             font=("Arial", 32, "bold"), bg=self.colors["card_bg"], 
                             fg=self.colors["accent"])
        temp_label.pack(side=tk.RIGHT)

        # Weather description and icon
        desc_frame = tk.Frame(main_frame, bg=self.colors["card_bg"])
        desc_frame.pack(fill=tk.X, pady=10)

        description = weather['weather'][0]['description'].capitalize()
        desc_label = tk.Label(desc_frame, text=description, 
                             font=("Arial", 18), bg=self.colors["card_bg"], 
                             fg=self.colors["text_light"])
        desc_label.pack(side=tk.LEFT)

        # Weather icon
        try:
            icon_code = weather['weather'][0]['icon']
            url = f"http://openweathermap.org/img/wn/{icon_code}@4x.png"
            response = requests.get(url, timeout=10)
            img_data = response.content
            img = Image.open(BytesIO(img_data))
            img = img.resize((120, 120), Image.Resampling.LANCZOS)
            self.icon_img = ImageTk.PhotoImage(img)
            
            icon_label = tk.Label(desc_frame, image=self.icon_img, bg=self.colors["card_bg"])
            icon_label.pack(side=tk.RIGHT)
        except:
            pass  # Skip icon if there's an error

        # Additional weather details
        details_frame = tk.Frame(self.weather_content, bg=self.colors["card_bg"])
        details_frame.pack(fill=tk.X, pady=20)

        # Create detail cards
        details = [
            ("💧 Humidity", f"{weather['main']['humidity']}%"),
            ("💨 Wind Speed", f"{weather.get('wind', {}).get('speed', 'N/A')} m/s"),
            ("🔽 Pressure", f"{weather['main']['pressure']} hPa"),
            ("👁️ Visibility", f"{weather.get('visibility', 'N/A')} m")
        ]

        for i, (label, value) in enumerate(details):
            detail_card = tk.Frame(details_frame, bg="#2a3c5f", padx=15, pady=10)
            detail_card.grid(row=i//2, column=i%2, padx=10, pady=5, sticky="ew")
            details_frame.grid_columnconfigure(i%2, weight=1)

            label_widget = tk.Label(detail_card, text=label, font=("Arial", 10),
                                   bg="#2a3c5f", fg=self.colors["text_light"])
            label_widget.pack(anchor="w")

            value_widget = tk.Label(detail_card, text=value, font=("Arial", 14, "bold"),
                                   bg="#2a3c5f", fg=self.colors["accent"])
            value_widget.pack(anchor="w")

    def show_forecast_chart(self):
        city = self.city_entry.get().strip()
        if not city:
            messagebox.showwarning("Input Error", "Please enter a city name")
            return

        try:
            forecast = self.api.get_forecast(city)
            if forecast and "list" in forecast:
                # Clear previous chart and message
                for widget in self.chart_frame.winfo_children():
                    widget.destroy()

                # Extract data for chart
                times = [item['dt_txt'] for item in forecast['list'][:10]]
                temps = [item['main']['temp'] for item in forecast['list'][:10]]

                # Create figure using matplotlib Figure
                fig = Figure(figsize=(10, 5), facecolor=self.colors["card_bg"], dpi=100)
                ax = fig.add_subplot(111)
                ax.set_facecolor(self.colors["card_bg"])
                
                # Plot the data
                ax.plot(times, temps, marker='o', linewidth=3, 
                       color=self.colors["accent"], markersize=8,
                       markerfacecolor=self.colors["primary"])
                
                # Customize the chart
                ax.set_title(f"Temperature Forecast for {city}", 
                           fontsize=16, fontweight='bold', color='white', pad=20)
                ax.set_xlabel("Time", fontsize=12, color='white')
                ax.set_ylabel("Temperature (°C)", fontsize=12, color='white')
                
                # Style the axes
                ax.tick_params(axis='x', colors='white', labelsize=10, rotation=45)
                ax.tick_params(axis='y', colors='white', labelsize=10)
                ax.grid(True, alpha=0.3)
                
                # Adjust layout
                fig.tight_layout()

                # Create canvas and display
                canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
                canvas.draw()
                canvas_widget = canvas.get_tk_widget()
                canvas_widget.config(bg=self.colors["card_bg"])
                canvas_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            else:
                # Show error message in chart frame
                for widget in self.chart_frame.winfo_children():
                    widget.destroy()
                error_label = tk.Label(self.chart_frame, text="❌ Could not fetch forecast data", 
                                      font=("Arial", 12), bg=self.colors["card_bg"], 
                                      fg=self.colors["error"])
                error_label.pack(expand=True)
                
        except Exception as e:
            # Show error message in chart frame
            for widget in self.chart_frame.winfo_children():
                widget.destroy()
            error_label = tk.Label(self.chart_frame, text=f"❌ Error: {str(e)}", 
                                  font=("Arial", 12), bg=self.colors["card_bg"], 
                                  fg=self.colors["error"])
            error_label.pack(expand=True)

    def select_favorite(self):
        city = self.favorite_var.get()
        self.city_entry.delete(0, tk.END)
        self.city_entry.insert(0, city)
        self.show_weather()

    def update_dropdown(self):
        for widget in self.dropdown_frame.winfo_children():
            widget.destroy()
            
        if self.data.favorites:
            self.favorite_var = tk.StringVar()
            self.favorite_var.set(self.data.favorites[0])
            
            # Modern dropdown styling
            style = ttk.Style()
            style.theme_use('clam')
            style.configure("Modern.TMenubutton", 
                           background=self.colors["primary"],
                           foreground="white",
                           font=("Arial", 11),
                           relief="flat")
            
            dropdown = ttk.OptionMenu(self.dropdown_frame, self.favorite_var, 
                                     self.data.favorites[0], *self.data.favorites)
            dropdown.config(style="Modern.TMenubutton")
            dropdown.pack(side=tk.LEFT, padx=(0, 10))
            
            select_btn = tk.Button(self.dropdown_frame, text="🚀 Load Favorite", 
                                  command=self.select_favorite,
                                  font=("Arial", 11, "bold"), bg=self.colors["success"], 
                                  fg="white", bd=0, cursor="hand2", relief="flat")
            select_btn.pack(side=tk.LEFT)
            
            self.setup_button_hover(select_btn, self.colors["success"], self.colors["accent"])
        else:
            no_fav_label = tk.Label(self.dropdown_frame, text="No favorites yet. Search for a city to add it!", 
                                   font=("Arial", 11), bg=self.colors["card_bg"], 
                                   fg=self.colors["text_light"])
            no_fav_label.pack()

    def run(self):
        self.root.mainloop()