# Fuel.py
# Simulated car gasoline dashboard, full screen, rainforest theme

import math
import random
import time
import tkinter as tk
from tkinter import messagebox
from tkinter import font as tkfont


# Same rainforest palette as Welcome.py
BG_COLOR = "#0d1f1a"
PANEL = "#143028"
TEXT_MAIN = "#e8f5e9"
TEXT_SECONDARY = "#a8d5c0"
ACCENT = "#7dcea0"
DIM = "#5d8a76"
EMPTY_SEGMENT = "#22443a"
WARN_COLOR = "#ffb74d"
CRIT_COLOR = "#e57373"

# Futuristic fonts, tried in order. The first one installed is used.
# (Orbitron is the best sci-fi look: free at fonts.google.com/specimen/Orbitron)
FONT_CHOICES = [
    "Orbitron", "Bahnschrift", "Eurostile", "Agency FB",
    "Consolas", "DejaVu Sans Mono", "Menlo", "Helvetica",
]


def pick_font(root):
    available = set(tkfont.families(root))
    for name in FONT_CHOICES:
        if name in available:
            return name
    return "Helvetica"


PRETEND_STATIONS = [
    {"name": "Speedway #4102", "lat": 42.9685, "lon": -85.6610, "price": 2.59},
    {"name": "Meijer Express", "lat": 42.9560, "lon": -85.6750, "price": 2.49},
    {"name": "Shell Station", "lat": 42.9740, "lon": -85.6540, "price": 2.69},
    {"name": "Marathon Gas", "lat": 42.9510, "lon": -85.6590, "price": 2.55},
    {"name": "BP Connect", "lat": 42.9810, "lon": -85.6790, "price": 2.65},
    {"name": "Costco Gas", "lat": 42.9450, "lon": -85.6700, "price": 2.29},
    {"name": "Sunoco", "lat": 42.9700, "lon": -85.6850, "price": 2.62},
    {"name": "Circle K", "lat": 42.9620, "lon": -85.6520, "price": 2.58},
]


class GasolineScreen:

    def __init__(
        self,
        tank_capacity=15.0,
        current_fuel=15.0,
        mpg=28.0,
        fill_side="Right",
        start_lat=42.9634,
        start_lon=-85.6681,
        speed_mph=35.0,
        sim_speed_multiplier=12.0,
        start_balance=2500.0,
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
        self.start_lat = self.lat
        self.start_lon = self.lon
        self.speed_mph = max(0.0, float(speed_mph))
        self.heading_deg = random.uniform(0.0, 360.0)
        self.last_station_refresh = 0.0
        self.station_refresh_interval = 4.0

        # Fuel simulation (gallons consumed per minute).
        # Real burn = (speed / mpg) gallons per hour. The multiplier speeds it
        # up so changes are visible: 12 means a full tank lasts about 1 hour.
        # Lower it to make fuel drop slower (1.0 = real world, ~12 hours).
        self.sim_speed_multiplier = max(0.0, float(sim_speed_multiplier))
        if self.mpg > 0:
            real_burn_per_minute = (self.speed_mph / self.mpg) / 60.0
        else:
            real_burn_per_minute = 0.02
        self.fuel_burn_per_minute = real_burn_per_minute * self.sim_speed_multiplier

        self.last_update = time.monotonic()

        # Alert tracking
        self.low_alert_shown = False
        self.critical_alert_shown = False

        # Simulated gasoline price
        self.gas_price = 2.59

        # Money available to buy fuel
        self.balance = max(0.0, float(start_balance))

        # Nearby gas station information
        self.station_name = "Scanning..."
        self.station_distance = "--"
        self.station_price = self.gas_price
        self.station_trend = ""

        # Each station keeps a base price that its live price drifts around
        self.stations = [dict(s, base=s["price"]) for s in PRETEND_STATIONS]

        self.parent = parent
        self.root = None
        self.canvas = None
        self.fuel_label = None
        self.status_label = None
        self.info_labels = {}
        self.balance_label = None
        self.receipt_label = None

        # Display scaling (set in show_popup)
        self.S = 1.0
        self.family = "Helvetica"
        self.gauge_w = 560
        self.gauge_h = 110

    # ==========================================
    # SCALING HELPERS
    # ==========================================

    def _font(self, px, weight="normal"):
        return (self.family, -max(8, int(px * self.S)), weight)

    def _sp(self, px):
        return int(px * self.S)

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

        cos_lat = max(0.1, math.cos(math.radians(self.lat)))

        # If the car wanders too far, steer it back toward where it started
        miles_from_start = self.calculate_distance(
            self.lat, self.lon, self.start_lat, self.start_lon
        )
        if miles_from_start > 2.5:
            north = self.start_lat - self.lat
            east = (self.start_lon - self.lon) * cos_lat
            self.heading_deg = math.degrees(math.atan2(east, north)) % 360.0

        heading_rad = math.radians(self.heading_deg)
        d_lat = (distance_miles * math.cos(heading_rad)) / 69.0
        d_lon = (distance_miles * math.sin(heading_rad)) / (69.172 * cos_lat)

        self.lat += d_lat
        self.lon += d_lon

    def _drift_prices(self):
        """Random-walk every station's price around its base price."""
        for station in self.stations:
            base = station["base"]
            pull_back = (base - station["price"]) * 0.15
            step = random.uniform(-0.04, 0.04)
            new_price = station["price"] + pull_back + step

            # Occasional sale or spike for variety
            roll = random.random()
            if roll < 0.04:
                new_price -= random.uniform(0.08, 0.20)
            elif roll < 0.08:
                new_price += random.uniform(0.08, 0.20)

            station["price"] = round(max(base - 0.30, min(base + 0.30, new_price)), 2)

    def refresh_pretend_station(self, force=False):
        now = time.monotonic()
        if not force and (now - self.last_station_refresh) < self.station_refresh_interval:
            return

        self.last_station_refresh = now
        self._drift_prices()
        nearest = None
        nearest_dist = float("inf")

        for station in self.stations:
            dist = self.calculate_distance(
                self.lat, self.lon, station["lat"], station["lon"]
            )
            if dist < nearest_dist:
                nearest_dist = dist
                nearest = station

        if nearest is not None:
            if nearest["name"] == self.station_name:
                if nearest["price"] > self.station_price:
                    self.station_trend = "▲"
                elif nearest["price"] < self.station_price:
                    self.station_trend = "▼"
            else:
                self.station_trend = ""
            self.station_name = nearest["name"]
            self.station_distance = f"{nearest_dist:.1f} mi"
            self.station_price = nearest["price"]
            self.gas_price = nearest["price"]
        else:
            self.station_name = "No pretend station in range"
            self.station_distance = "--"

        self.update_station_display()

    # ==========================================
    # LITTLE ICON DRAWINGS (drawn on a 24x24 grid, then scaled up)
    # ==========================================

    def _draw_small_icon(self, canvas, icon_type):
        canvas.delete("all")
        main = ACCENT
        soft = TEXT_SECONDARY

        if icon_type == "fuel":
            # Fuel droplet
            canvas.create_oval(7, 8, 17, 18, fill=main, outline="")
            canvas.create_polygon(7, 12, 12, 3, 17, 12, fill=main, outline="")
        elif icon_type == "range":
            # Forward arrow
            canvas.create_line(3, 11, 17, 11, fill=main, width=2)
            canvas.create_polygon(13, 6, 20, 11, 13, 16, fill=main, outline="")
        elif icon_type == "mpg":
            # Mini gauge arc + needle
            canvas.create_arc(3, 4, 21, 22, start=0, extent=180, style="arc", outline=main, width=2)
            canvas.create_line(12, 13, 17, 8, fill=main, width=2)
        elif icon_type == "side":
            # Left/right tank indicator
            canvas.create_rectangle(7, 6, 17, 18, outline=soft, width=2)
            if self.fill_side == "Right":
                canvas.create_polygon(18, 9, 22, 12, 18, 15, fill=main, outline="")
            else:
                canvas.create_polygon(6, 9, 2, 12, 6, 15, fill=main, outline="")
        elif icon_type in ("cost_mile", "price"):
            # Coin / dollar tag
            canvas.create_oval(4, 4, 20, 20, outline=main, width=2)
            canvas.create_text(12, 12, text="$", fill=main, font=self._font(20, "bold"))
        elif icon_type == "cost_fill":
            # Plus badge for topping off tank
            canvas.create_rectangle(4, 4, 20, 20, outline=main, width=2)
            canvas.create_line(12, 7, 12, 17, fill=main, width=2)
            canvas.create_line(7, 12, 17, 12, fill=main, width=2)
        elif icon_type == "station":
            # Location pin
            canvas.create_oval(6, 3, 18, 15, fill=main, outline="")
            canvas.create_polygon(7, 13, 12, 21, 17, 13, fill=main, outline="")
        elif icon_type == "distance":
            # Distance dots
            canvas.create_oval(4, 10, 8, 14, fill=soft, outline="")
            canvas.create_line(8, 12, 16, 12, fill=DIM, width=2)
            canvas.create_oval(16, 10, 20, 14, fill=main, outline="")

    # ==========================================
    # FUEL GAUGE & CONTROLS
    # ==========================================

    def _set_receipt(self, text, color=None):
        if self.receipt_label is not None:
            self.receipt_label.config(text=text, fg=color or DIM)

    def refuel_tank(self):
        gallons_needed = self.gallons_to_full()
        price = self.gas_price

        if gallons_needed < 0.01:
            self._set_receipt("TANK ALREADY FULL", DIM)
            return

        if self.balance < 0.01:
            self._set_receipt("NOT ENOUGH FUNDS", CRIT_COLOR)
            return

        full_cost = round(gallons_needed * price, 2)
        if self.balance >= full_cost:
            gallons_bought = gallons_needed
            cost = full_cost
            self._set_receipt(f"-${cost:,.2f}  ({gallons_bought:.1f} gal)", ACCENT)
        else:
            # Not enough money for a full tank: buy what you can afford
            cost = round(self.balance, 2)
            gallons_bought = cost / price
            self._set_receipt(
                f"LOW FUNDS  -${cost:,.2f}  ({gallons_bought:.1f} gal)", WARN_COLOR
            )

        self.current_fuel = min(self.tank_capacity, self.current_fuel + gallons_bought)
        self.balance = max(0.0, round(self.balance - cost, 2))
        self.last_update = time.monotonic()
        self.update_gauge()
        self.update_information()

    def update_gauge(self):
        if self.fuel_label is None or self.canvas is None:
            return

        percent = self.fuel_percent()

        if percent <= 10.0:
            color = CRIT_COLOR
        elif percent <= 20.0:
            color = WARN_COLOR
        else:
            color = ACCENT

        self.fuel_label.config(text=f"{percent:.1f}%", fg=color)

        # Segmented futuristic bar
        gw = self.gauge_w
        bar_h = self._sp(60)
        segments = 24
        gap = self._sp(4)
        seg_w = (gw - gap * (segments - 1)) / segments
        filled = math.ceil(percent / 100.0 * segments - 0.001) if percent > 0 else 0

        self.canvas.delete("all")
        for i in range(segments):
            x0 = i * (seg_w + gap)
            self.canvas.create_rectangle(
                x0, 0, x0 + seg_w, bar_h,
                fill=color if i < filled else EMPTY_SEGMENT,
                outline="",
            )

        label_y = bar_h + self._sp(30)
        self.canvas.create_text(
            0, label_y, text="EMPTY", anchor="w",
            fill=DIM, font=self._font(22, "bold"),
        )
        self.canvas.create_text(
            gw, label_y, text="FULL", anchor="e",
            fill=DIM, font=self._font(22, "bold"),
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
            "Fuel Level": f"{self.current_fuel:.2f} / {self.tank_capacity:.1f} gal",
            "Miles to Empty": f"{self.miles_to_empty():.0f} miles",
            "Average MPG": f"{self.mpg:.1f} MPG",
            "Fill-up Side": f"{self.fill_side} ({side_arrow})",
            "Cost Per Mile": f"${self.cost_per_mile():.3f}",
            "Cost to Fill": f"${self.gallons_to_full() * self.gas_price:.2f}",
        }

        for name, value in values.items():
            if name in self.info_labels:
                self.info_labels[name].config(text=value)

        if self.balance_label is not None:
            self.balance_label.config(
                text=f"${self.balance:,.2f}",
                fg=ACCENT if self.balance >= 20.0 else CRIT_COLOR,
            )

        if percent <= 10.0:
            self.status_label.config(text="CRITICAL FUEL LEVEL", fg=CRIT_COLOR)
        elif percent <= 20.0:
            self.status_label.config(text="LOW FUEL - REFUEL SOON", fg=WARN_COLOR)
        else:
            self.status_label.config(text="FUEL LEVEL NORMAL", fg=ACCENT)

    def update_station_display(self):
        if "Station Name" in self.info_labels:
            self.info_labels["Station Name"].config(text=self.station_name)
        if "Station Distance" in self.info_labels:
            self.info_labels["Station Distance"].config(text=self.station_distance)
        if "Station Price" in self.info_labels:
            self.info_labels["Station Price"].config(
                text=f"${self.station_price:.2f} / gal {self.station_trend}".rstrip()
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

        # Time spent on a popup shouldn't count as driving time
        self.last_update = time.monotonic()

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

        # Full screen (ESC or HOME closes this window only)
        root.title("Car Fuel Screen (Simulated)")
        root.configure(bg=BG_COLOR)
        root.attributes("-fullscreen", True)
        root.bind("<Escape>", lambda event: root.destroy())

        # Scale everything to the screen (designed for a 1080 px tall screen)
        self.S = max(0.7, min(2.0, root.winfo_screenheight() / 1080))
        self.family = pick_font(root)
        self.gauge_w = self._sp(560)
        self.gauge_h = self._sp(110)
        sp = self._sp
        font = self._font

        # ---- Header: title in the middle, balance in its own top right column ----
        header = tk.Frame(root, bg=BG_COLOR)
        header.pack(fill="x", padx=sp(30), pady=(sp(25), sp(5)))
        header.columnconfigure(0, weight=1, uniform="hdr")
        header.columnconfigure(1, weight=0)
        header.columnconfigure(2, weight=1, uniform="hdr")

        title_block = tk.Frame(header, bg=BG_COLOR)
        title_block.grid(row=0, column=1, sticky="n")

        tk.Label(
            title_block,
            text="F U E L   D A S H B O A R D",
            font=font(46, "bold"),
            fg=TEXT_MAIN,
            bg=BG_COLOR,
        ).pack()
        tk.Frame(title_block, bg=ACCENT, height=2, width=sp(700)).pack(pady=sp(10))

        balance_box = tk.Frame(
            header,
            bg=PANEL,
            highlightbackground=ACCENT,
            highlightthickness=2,
            padx=sp(20),
            pady=sp(8),
        )
        balance_box.grid(row=0, column=2, sticky="ne")

        tk.Label(
            balance_box,
            text="B A L A N C E",
            font=font(16, "bold"),
            fg=TEXT_SECONDARY,
            bg=PANEL,
        ).pack(anchor="e")

        self.balance_label = tk.Label(
            balance_box,
            text=f"${self.balance:,.2f}",
            font=font(34, "bold"),
            fg=ACCENT,
            bg=PANEL,
        )
        self.balance_label.pack(anchor="e")

        # Wraps onto a second line instead of stretching the box sideways
        self.receipt_label = tk.Label(
            balance_box,
            text="",
            font=font(15),
            fg=DIM,
            bg=PANEL,
            wraplength=sp(280),
            justify="right",
        )
        self.receipt_label.pack(anchor="e")

        # ---- Buttons (packed before the body so they never get pushed off) ----
        button_frame = tk.Frame(root, bg=BG_COLOR)
        button_frame.pack(side="bottom", pady=sp(25))

        def make_button(text, bg, active_bg, command):
            tk.Button(
                button_frame,
                text=text,
                font=font(24, "bold"),
                bg=bg,
                fg="white",
                activebackground=active_bg,
                activeforeground="white",
                relief="flat",
                padx=sp(30),
                pady=sp(14),
                cursor="hand2",
                command=command,
            ).pack(side="left", padx=sp(12))

        make_button(
            "FORCE STATION SCAN", "#1a6b4f", "#145a42",
            lambda: self.refresh_pretend_station(force=True),
        )
        make_button("REFUEL TANK", "#2e7d32", "#256628", self.refuel_tank)
        make_button("⌂  HOME", "#143028", "#1d4538", root.destroy)

        # ---- Two panel body ----
        body = tk.Frame(root, bg=BG_COLOR)
        body.pack(expand=True, fill="both", padx=sp(60), pady=sp(5))
        body.rowconfigure(0, weight=1)
        body.columnconfigure(0, weight=2, uniform="cols")
        body.columnconfigure(1, weight=3, uniform="cols")

        left = tk.Frame(
            body, bg=PANEL, highlightbackground=ACCENT, highlightthickness=2
        )
        left.grid(row=0, column=0, sticky="nsew", padx=sp(15), pady=sp(10))

        right = tk.Frame(
            body, bg=PANEL, highlightbackground=ACCENT, highlightthickness=2
        )
        right.grid(row=0, column=1, sticky="nsew", padx=sp(15), pady=sp(10))

        # ---- Left panel: big percentage + gauge ----
        left_inner = tk.Frame(left, bg=PANEL)
        left_inner.pack(expand=True)

        tk.Label(
            left_inner,
            text="F U E L   L E V E L",
            font=font(28, "bold"),
            fg=TEXT_SECONDARY,
            bg=PANEL,
        ).pack(pady=(0, sp(10)))

        self.fuel_label = tk.Label(
            left_inner, text="", font=font(140, "bold"), bg=PANEL
        )
        self.fuel_label.pack(pady=sp(10))

        self.canvas = tk.Canvas(
            left_inner,
            width=self.gauge_w,
            height=self.gauge_h,
            bg=PANEL,
            highlightthickness=0,
        )
        self.canvas.pack(pady=sp(10))

        self.status_label = tk.Label(
            left_inner,
            text="FUEL LEVEL NORMAL",
            font=font(34, "bold"),
            bg=PANEL,
            fg=ACCENT,
        )
        self.status_label.pack(pady=(sp(15), 0))

        # ---- Right panel: information ----
        right_inner = tk.Frame(right, bg=PANEL)
        right_inner.pack(expand=True, fill="x", padx=sp(35))

        def add_section(title):
            tk.Label(
                right_inner,
                text=title,
                font=font(30, "bold"),
                fg=ACCENT,
                bg=PANEL,
            ).pack(anchor="w", pady=(sp(8), sp(4)))
            tk.Frame(right_inner, bg=DIM, height=2).pack(fill="x", pady=(0, sp(8)))

        icon_px = sp(40)
        icon_scale = icon_px / 24.0

        def add_visual_row(icon_type, name, value):
            row = tk.Frame(right_inner, bg=PANEL)
            row.pack(fill="x", pady=sp(5))

            icon_canvas = tk.Canvas(
                row,
                width=icon_px,
                height=icon_px,
                bg=PANEL,
                highlightthickness=0,
            )
            icon_canvas.pack(side="left", padx=(0, sp(14)))
            self._draw_small_icon(icon_canvas, icon_type)
            icon_canvas.scale("all", 0, 0, icon_scale, icon_scale)

            tk.Label(
                row,
                text=name.upper(),
                font=font(22),
                fg=TEXT_SECONDARY,
                bg=PANEL,
                width=16,
                anchor="w",
            ).pack(side="left")

            value_label = tk.Label(
                row,
                text=value,
                font=font(26, "bold"),
                fg=TEXT_MAIN,
                bg=PANEL,
                anchor="w",
            )
            value_label.pack(side="left")
            self.info_labels[name] = value_label

        add_section("VEHICLE INFORMATION")
        add_visual_row("fuel", "Fuel Level", "")
        add_visual_row("range", "Miles to Empty", "")
        add_visual_row("mpg", "Average MPG", "")
        add_visual_row("side", "Fill-up Side", "")
        add_visual_row("cost_mile", "Cost Per Mile", "")
        add_visual_row("cost_fill", "Cost to Fill", "")

        add_section("NEAREST GAS STATION")
        add_visual_row("station", "Station Name", "Scanning...")
        add_visual_row("distance", "Station Distance", "--")
        add_visual_row("price", "Station Price", f"${self.station_price:.2f} / gal")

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
        current_fuel=15.0,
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