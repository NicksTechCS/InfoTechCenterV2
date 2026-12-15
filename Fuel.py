# Fuel.py
# Simulated car gasoline dashboard with custom little icons (no GPS readout)

import math
import random
import time
import tkinter as tk
from tkinter import messagebox


PRETEND_STATIONS = [
    {"name": "Speedway #4102", "lat": 42.9685, "lon": -85.6610, "price": 3.49},
    {"name": "Meijer Express", "lat": 42.9560, "lon": -85.6750, "price": 3.39},
    {"name": "Shell Station", "lat": 42.9740, "lon": -85.6540, "price": 3.59},
    {"name": "Marathon Gas", "lat": 42.9510, "lon": -85.6590, "price": 3.45},
    {"name": "BP Connect", "lat": 42.9810, "lon": -85.6790, "price": 3.64},
]


class GasolineScreen:

    def __init__(
        self,
        tank_capacity=15.0,
        current_fuel=10.5,
        mpg=28.0,
        fill_side="Right",
        start_lat=42.9634,
        start_lon=-85.6681,
        speed_mph=35.0,
        parent=None,
    ):
        if tank_capacity <= 0:
            raise ValueError("tank_capacity must be greater than 0")

        self.tank_capacity = float(tank_capacity)
        self.current_fuel = max(0.0, min(self.tank_capacity, float(current_fuel)))
        self.mpg = max(0.0, float(mpg))
        self.fill_side = fill_side if fill_side in ("Left", "Right") else "Right"

        # Background pretend movement & station scan state
        self.lat = float(start_lat)
        self.lon = float(start_lon)
        self.speed_mph = max(0.0, float(speed_mph))
        self.heading_deg = random.uniform(0.0, 360.0)
        self.last_station_refresh = 0.0
        self.station_refresh_interval = 4.0

        # Fuel simulation (gallons consumed per minute)
        if self.mpg > 0:
            self.fuel_burn_per_minute = max(
                0.02, (self.speed_mph / self.mpg) * (self.speed_mph / 60.0)
            )
        else:
            self.fuel_burn_per_minute = 0.06

        self.last_update = time.monotonic()

        # Alert tracking
        self.low_alert_shown = False
        self.critical_alert_shown = False

        # Simulated gasoline price
        self.gas_price = 3.49

        # Nearby gas station information
        self.station_name = "Scanning..."
        self.station_distance = "--"
        self.station_price = self.gas_price

        self.parent = parent
        self.root = None
        self.canvas = None
        self.fuel_label = None
        self.status_label = None
        self.info_labels = {}

    # ==========================================
    # FUEL & COST CALCULATIONS
    # ==========================================

    def fuel_percent(self):
        return max(0.0, min(100.0, (self.current_fuel / self.tank_capacity) * 100.0))

    def miles_to_empty(self):
        return self.current_fuel * self.mpg

    def gallons_to_full(self):
        return max(0.0, self.tank_capacity - self.current_fuel)

    def cost_per_mile(self):
        if self.mpg <= 0:
            return 0.0
        return self.gas_price / self.mpg

    # ==========================================
    # DISTANCE & PRETEND STATION DISCOVERY
    # ==========================================

    def calculate_distance(self, lat1, lon1, lat2, lon2):
        earth_radius_miles = 3958.8

        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        d_lat = math.radians(lat2 - lat1)
        d_lon = math.radians(lon2 - lon1)

        a = (
            math.sin(d_lat / 2) ** 2
            + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(d_lon / 2) ** 2
        )
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))

        return earth_radius_miles * c

    def _advance_pretend_gps(self, elapsed_seconds):
        if self.current_fuel <= 0.0 or self.speed_mph <= 0.0:
            return

        self.heading_deg = (self.heading_deg + random.uniform(-12.0, 12.0)) % 360.0
        distance_miles = self.speed_mph * (elapsed_seconds / 3600.0)

        heading_rad = math.radians(self.heading_deg)
        d_lat = (distance_miles * math.cos(heading_rad)) / 69.0
        cos_lat = max(0.1, math.cos(math.radians(self.lat)))
        d_lon = (distance_miles * math.sin(heading_rad)) / (69.172 * cos_lat)

        self.lat += d_lat
        self.lon += d_lon

    def refresh_pretend_station(self, force=False):
        now = time.monotonic()
        if not force and (now - self.last_station_refresh) < self.station_refresh_interval:
            return

        self.last_station_refresh = now
        nearest = None
        nearest_dist = float("inf")

        for station in PRETEND_STATIONS:
            dist = self.calculate_distance(
                self.lat, self.lon, station["lat"], station["lon"]
            )
            if dist < nearest_dist:
                nearest_dist = dist
                nearest = station

        if nearest is not None:
            self.station_name = nearest["name"]
            self.station_distance = f"{nearest_dist:.1f} mi"
            self.station_price = nearest["price"]
            self.gas_price = nearest["price"]
        else:
            self.station_name = "No pretend station in range"
            self.station_distance = "--"

        self.update_station_display()

    # ==========================================
    # LITTLE ICON DRAWINGS
    # ==========================================

    def _draw_small_icon(self, canvas, icon_type):
        canvas.delete("all")
        if icon_type == "fuel":
            # Fuel droplet
            canvas.create_oval(7, 8, 17, 18, fill="#44ff88", outline="")
            canvas.create_polygon(7, 12, 12, 3, 17, 12, fill="#44ff88", outline="")
        elif icon_type == "range":
            # Forward arrow
            canvas.create_line(3, 11, 17, 11, fill="#66b3ff", width=2)
            canvas.create_polygon(13, 6, 20, 11, 13, 16, fill="#66b3ff", outline="")
        elif icon_type == "mpg":
            # Mini gauge arc + needle
            canvas.create_arc(3, 4, 21, 22, start=0, extent=180, style="arc", outline="#ffaa00", width=2)
            canvas.create_line(12, 13, 17, 8, fill="#ffaa00", width=2)
        elif icon_type == "side":
            # Left/right tank indicator
            canvas.create_rectangle(7, 6, 17, 18, outline="#cccccc", width=2)
            if self.fill_side == "Right":
                canvas.create_polygon(18, 9, 22, 12, 18, 15, fill="#44ff88", outline="")
            else:
                canvas.create_polygon(6, 9, 2, 12, 6, 15, fill="#44ff88", outline="")
        elif icon_type == "cost_mile":
            # Coin / dollar tag
            canvas.create_oval(4, 4, 20, 20, outline="#ffd166", width=2)
            canvas.create_text(12, 12, text="$", fill="#ffd166", font=("Helvetica", 9, "bold"))
        elif icon_type == "cost_fill":
            # Plus badge for topping off tank
            canvas.create_rectangle(4, 4, 20, 20, outline="#44ff88", width=2)
            canvas.create_line(12, 7, 12, 17, fill="#44ff88", width=2)
            canvas.create_line(7, 12, 17, 12, fill="#44ff88", width=2)
        elif icon_type == "station":
            # Location pin
            canvas.create_oval(6, 3, 18, 15, fill="#ff6b6b", outline="")
            canvas.create_polygon(7, 13, 12, 21, 17, 13, fill="#ff6b6b", outline="")
        elif icon_type == "distance":
            # Distance dots
            canvas.create_oval(4, 10, 8, 14, fill="#66b3ff", outline="")
            canvas.create_line(8, 12, 16, 12, fill="#aaaaaa", width=2)
            canvas.create_oval(16, 10, 20, 14, fill="#44ff88", outline="")
        elif icon_type == "price":
            # Price tag
            canvas.create_oval(4, 4, 20, 20, outline="#ffd166", width=2)
            canvas.create_text(12, 12, text="$", fill="#ffd166", font=("Helvetica", 9, "bold"))

    # ==========================================
    # FUEL GAUGE & CONTROLS
    # ==========================================

    def refuel_tank(self):
        self.current_fuel = self.tank_capacity
        self.low_alert_shown = False
        self.critical_alert_shown = False
        self.last_update = time.monotonic()
        self.update_gauge()
        self.update_information()
        self.refresh_pretend_station(force=True)

    def update_gauge(self):
        if self.fuel_label is None or self.canvas is None:
            return

        percent = self.fuel_percent()

        if percent <= 10.0:
            color = "#ff3333"
        elif percent <= 20.0:
            color = "#ffaa00"
        else:
            color = "#44ff88"

        self.fuel_label.config(text=f"{percent:.1f}%", fg=color)

        self.canvas.delete("all")
        self.canvas.create_rectangle(0, 8, 420, 30, fill="#333333", outline="")

        fill_width = 420.0 * (percent / 100.0)
        if fill_width > 0:
            self.canvas.create_rectangle(0, 8, fill_width, 30, fill=color, outline="")

        self.canvas.create_text(
            210,
            48,
            text="EMPTY                                      FULL",
            fill="#aaaaaa",
            font=("Helvetica", 9),
        )

    # ==========================================
    # DASHBOARD INFORMATION
    # ==========================================

    def update_information(self):
        if self.status_label is None:
            return

        percent = self.fuel_percent()
        side_arrow = "->" if self.fill_side == "Right" else "<-"

        values = {
            "Fuel Level": f"{self.current_fuel:.2f} / {self.tank_capacity:.1f} gallons",
            "Miles to Empty": f"{self.miles_to_empty():.0f} miles",
            "Average MPG": f"{self.mpg:.1f} MPG",
            "Fill-up Side": f"{self.fill_side} ({side_arrow})",
            "Cost Per Mile": f"${self.cost_per_mile():.3f}",
            "Cost to Fill": f"${self.gallons_to_full() * self.gas_price:.2f}",
        }

        for name, value in values.items():
            if name in self.info_labels:
                self.info_labels[name].config(text=value)

        if percent <= 10.0:
            self.status_label.config(text="CRITICAL FUEL LEVEL", fg="#ff3333")
        elif percent <= 20.0:
            self.status_label.config(text="LOW FUEL - REFUEL SOON", fg="#ffaa00")
        else:
            self.status_label.config(text="FUEL LEVEL NORMAL", fg="#44ff88")

    def update_station_display(self):
        if "Station Name" in self.info_labels:
            self.info_labels["Station Name"].config(text=self.station_name)
        if "Station Distance" in self.info_labels:
            self.info_labels["Station Distance"].config(text=self.station_distance)
        if "Station Price" in self.info_labels:
            self.info_labels["Station Price"].config(
                text=f"${self.station_price:.2f} / gallon"
            )

    # ==========================================
    # AUTOMATIC SIMULATION LOOP
    # ==========================================

    def simulate_fuel(self):
        if self.root is None:
            return

        try:
            if not self.root.winfo_exists():
                return
        except tk.TclError:
            return

        now = time.monotonic()
        elapsed = max(0.0, now - self.last_update)
        self.last_update = now

        self._advance_pretend_gps(elapsed)

        fuel_used = self.fuel_burn_per_minute * (elapsed / 60.0)
        self.current_fuel = max(0.0, self.current_fuel - fuel_used)

        percent = self.fuel_percent()

        if percent > 20.0:
            self.low_alert_shown = False
        if percent > 10.0:
            self.critical_alert_shown = False

        self.update_gauge()
        self.update_information()
        self.refresh_pretend_station(force=False)

        # parent=self.root keeps the warning in front of the full screen window
        if percent <= 20.0 and not self.low_alert_shown:
            self.low_alert_shown = True
            messagebox.showwarning(
                "Low Fuel Warning",
                "Your fuel level is getting low!\n\n"
                f"Remaining: {self.current_fuel:.2f} gallons\n"
                f"Miles remaining: {self.miles_to_empty():.0f}",
                parent=self.root,
            )

        if percent <= 10.0 and not self.critical_alert_shown:
            self.critical_alert_shown = True
            messagebox.showwarning(
                "Critical Fuel Warning",
                "CRITICAL FUEL LEVEL!\n\n"
                "Please plan to refuel soon.\n"
                f"Remaining: {self.current_fuel:.2f} gallons",
                parent=self.root,
            )

        try:
            if self.root.winfo_exists():
                self.root.after(1000, self.simulate_fuel)
        except tk.TclError:
            pass

    # ==========================================
    # DASHBOARD GUI
    # ==========================================

    def show_popup(self):
        root = tk.Toplevel(self.parent) if self.parent is not None else tk.Tk()
        self.root = root
        self.last_update = time.monotonic()

        # Full screen (ESC closes this window only)
        root.title("Car Fuel Screen (Simulated)")
        root.configure(bg="#121212")
        root.attributes("-fullscreen", True)
        root.bind("<Escape>", lambda event: root.destroy())

        # Content is centered on the full screen
        main = tk.Frame(root, bg="#121212", padx=25, pady=12)
        main.pack(expand=True)

        tk.Label(
            main,
            text="GASOLINE DASHBOARD",
            font=("Helvetica", 22, "bold"),
            fg="white",
            bg="#121212",
        ).pack(pady=8)

        self.fuel_label = tk.Label(
            main, text="", font=("Helvetica", 44, "bold"), bg="#121212"
        )
        self.fuel_label.pack()

        self.canvas = tk.Canvas(
            main, width=420, height=60, bg="#121212", highlightthickness=0
        )
        self.canvas.pack(pady=5)

        self.status_label = tk.Label(
            main,
            text="FUEL LEVEL NORMAL",
            font=("Helvetica", 13, "bold"),
            bg="#121212",
            fg="#44ff88",
        )
        self.status_label.pack(pady=5)

        tk.Frame(main, bg="#444444", height=2).pack(fill="x", pady=10)

        tk.Label(
            main,
            text="VEHICLE INFORMATION",
            font=("Helvetica", 14, "bold"),
            fg="white",
            bg="#121212",
        ).pack(anchor="w", pady=4)

        info = tk.Frame(main, bg="#121212")
        info.pack(fill="x")

        def add_visual_row(icon_type, name, value):
            row = tk.Frame(info, bg="#121212")
            row.pack(fill="x", pady=4)

            icon_canvas = tk.Canvas(
                row,
                width=24,
                height=24,
                bg="#121212",
                highlightthickness=0,
            )
            icon_canvas.pack(side="left", padx=(0, 8))
            self._draw_small_icon(icon_canvas, icon_type)

            tk.Label(
                row,
                text=name,
                font=("Helvetica", 11),
                fg="#aaaaaa",
                bg="#121212",
                width=17,
                anchor="w",
            ).pack(side="left")

            value_label = tk.Label(
                row,
                text=value,
                font=("Helvetica", 11, "bold"),
                fg="white",
                bg="#121212",
                anchor="w",
            )
            value_label.pack(side="left")
            self.info_labels[name] = value_label

        add_visual_row("fuel", "Fuel Level", "")
        add_visual_row("range", "Miles to Empty", "")
        add_visual_row("mpg", "Average MPG", "")
        add_visual_row("side", "Fill-up Side", "")
        add_visual_row("cost_mile", "Cost Per Mile", "")
        add_visual_row("cost_fill", "Cost to Fill", "")

        tk.Frame(main, bg="#444444", height=2).pack(fill="x", pady=10)

        tk.Label(
            main,
            text="NEAREST GAS STATION",
            font=("Helvetica", 14, "bold"),
            fg="white",
            bg="#121212",
        ).pack(anchor="w", pady=4)

        add_visual_row("station", "Station Name", "Scanning...")
        add_visual_row("distance", "Station Distance", "--")
        add_visual_row("price", "Station Price", f"${self.station_price:.2f} / gallon")

        button_frame = tk.Frame(main, bg="#121212")
        button_frame.pack(pady=14)

        tk.Button(
            button_frame,
            text="FORCE STATION SCAN",
            font=("Helvetica", 10, "bold"),
            bg="#167c50",
            fg="white",
            activebackground="#229966",
            relief="flat",
            padx=12,
            pady=6,
            command=lambda: self.refresh_pretend_station(force=True),
        ).pack(side="left", padx=6)

        tk.Button(
            button_frame,
            text="REFUEL TANK",
            font=("Helvetica", 10, "bold"),
            bg="#2b4c7e",
            fg="white",
            activebackground="#3a65a6",
            relief="flat",
            padx=12,
            pady=6,
            command=self.refuel_tank,
        ).pack(side="left", padx=6)

        tk.Button(
            button_frame,
            text="CLOSE (ESC)",
            font=("Helvetica", 10, "bold"),
            bg="#7e2b2b",
            fg="white",
            activebackground="#a63a3a",
            relief="flat",
            padx=12,
            pady=6,
            command=root.destroy,
        ).pack(side="left", padx=6)

        self.update_gauge()
        self.update_information()
        self.refresh_pretend_station(force=True)

        root.lift()
        root.focus_force()
        self.root.after(1000, self.simulate_fuel)
        if self.parent is None:
            root.mainloop()


if __name__ == "__main__":
    car = GasolineScreen(
        tank_capacity=15.0,
        current_fuel=10.5,
        mpg=28.0,
        fill_side="Right",
        start_lat=42.9634,
        start_lon=-85.6681,
        speed_mph=35.0,
    )
    car.show_popup()


# Function called by the Fuel button in Welcome.py.
def open_fuel_screen(parent):
    car = GasolineScreen(parent=parent)
    car.show_popup()
    return car