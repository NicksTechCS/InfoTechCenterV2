import random
from datetime import datetime
import tkinter as tk


class CarWeatherScreen:
    COLORS = {
        "rain": "#1f6feb",
        "snow": "#a371f7",
        "wind": "#d29922",
        "clear": "#238636",
    }

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Driver Weather Assist")
        self.root.geometry("480x720")
        self.root.configure(bg="#0d1117")
        self.root.resizable(False, False)

        # Color palette
        self.bg = "#0d1117"
        self.card = "#161b22"
        self.text = "#e6edf3"
        self.accent = "#58a6ff"
        self.warning_bg = "#3d1a1a"
        self.warning_fg = "#ff7b72"
        self.muted = "#8b949e"

        self._clock_job = None
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self.create_widgets()
        self.load_demo_data()

    def create_widgets(self):
        # ── Header ──────────────────────────────────────────────
        header = tk.Frame(self.root, bg=self.bg)
        header.pack(fill="x", padx=20, pady=(16, 6))

        tk.Label(
            header,
            text="ROUTE WEATHER",
            font=("Segoe UI", 11, "bold"),
            fg=self.muted,
            bg=self.bg,
        ).pack(side="left")

        self.time_label = tk.Label(
            header,
            text="",
            font=("Segoe UI", 11),
            fg=self.muted,
            bg=self.bg,
        )
        self.time_label.pack(side="right")
        self.update_clock()

        # ── Main temperature card ───────────────────────────────
        temp_card = tk.Frame(self.root, bg=self.card, padx=20, pady=16)
        temp_card.pack(fill="x", padx=16, pady=6)

        self.actual_temp_label = tk.Label(
            temp_card,
            text="45°F",
            font=("Segoe UI", 36, "bold"),
            fg=self.text,
            bg=self.card,
        )
        self.actual_temp_label.pack(anchor="w")

        top_row = tk.Frame(temp_card, bg=self.card)
        top_row.pack(fill="x", pady=(6, 0))

        self.icon_label = tk.Label(
            top_row,
            text="🌧️",
            font=("Segoe UI Emoji", 42),
            bg=self.card,
            fg=self.text,
        )
        self.icon_label.pack(side="left")

        temp_col = tk.Frame(top_row, bg=self.card)
        temp_col.pack(side="left", padx=16)

        self.feels_label = tk.Label(
            temp_col,
            text="Feels like 42°F",
            font=("Segoe UI", 18, "bold"),
            fg=self.text,
            bg=self.card,
        )
        self.feels_label.pack(anchor="w")

        self.high_low_label = tk.Label(
            temp_col,
            text="H: 48°   L: 36°",
            font=("Segoe UI", 13),
            fg=self.muted,
            bg=self.card,
        )
        self.high_low_label.pack(anchor="w", pady=(4, 0))

        # ── Stats row ───────────────────────────────────────────
        stats = tk.Frame(self.root, bg=self.bg)
        stats.pack(fill="x", padx=16, pady=8)

        self.wind_box = self._stat_box(stats, "WIND", "12 mph")
        self.precip_box = self._stat_box(stats, "PRECIP", "65%")
        self.vis_box = self._stat_box(stats, "VISIBILITY", "4 mi")

        # ── Fixed alert slot (prevents layout jump) ─────────────
        self.alert_container = tk.Frame(self.root, bg=self.bg, height=52)
        self.alert_container.pack(fill="x", padx=16, pady=(4, 2))
        self.alert_container.pack_propagate(False)

        self.warning_frame = tk.Frame(
            self.alert_container, bg=self.warning_bg, padx=16, pady=10
        )
        self.warning_label = tk.Label(
            self.warning_frame,
            text="",
            font=("Segoe UI", 12, "bold"),
            fg=self.warning_fg,
            bg=self.warning_bg,
        )
        self.warning_label.pack()

        # ── Color-coded route ahead ─────────────────────────────
        route_header = tk.Label(
            self.root,
            text="ROUTE CONDITIONS AHEAD",
            font=("Segoe UI", 11, "bold"),
            fg=self.muted,
            bg=self.bg,
        )
        route_header.pack(anchor="w", padx=20, pady=(12, 6))

        self.route_canvas = tk.Canvas(
            self.root, height=70, bg=self.card, highlightthickness=0
        )
        self.route_canvas.pack(fill="x", padx=16)
        self.route_canvas.bind("<Configure>", self._on_canvas_resize)

        # Legend
        legend = tk.Frame(self.root, bg=self.bg)
        legend.pack(fill="x", padx=16, pady=10)

        self._legend_item(legend, self.COLORS["rain"], "Rain")
        self._legend_item(legend, self.COLORS["snow"], "Snow / Ice")
        self._legend_item(legend, self.COLORS["wind"], "Crosswinds")
        self._legend_item(legend, self.COLORS["clear"], "Clear")

        # ── Demo button ─────────────────────────────────────────
        btn_frame = tk.Frame(self.root, bg=self.bg)
        btn_frame.pack(side="bottom", fill="x", padx=16, pady=16)

        tk.Button(
            btn_frame,
            text="Simulate New Conditions",
            command=self.randomize_demo,
            font=("Segoe UI", 11),
            bg="#21262d",
            fg=self.text,
            activebackground="#30363d",
            activeforeground=self.text,
            relief="flat",
            padx=12,
            pady=10,
        ).pack(fill="x")

        self._current_route = []

    def _stat_box(self, parent, title: str, value: str) -> tk.Label:
        box = tk.Frame(parent, bg=self.card, padx=12, pady=10)
        box.pack(side="left", expand=True, fill="x", padx=4)

        tk.Label(
            box, text=title, font=("Segoe UI", 9), fg=self.muted, bg=self.card
        ).pack()
        val = tk.Label(
            box, text=value, font=("Segoe UI", 16, "bold"), fg=self.text, bg=self.card
        )
        val.pack()
        return val

    def _legend_item(self, parent, color: str, text: str):
        frame = tk.Frame(parent, bg=self.bg)
        frame.pack(side="left", padx=8)
        tk.Label(
            frame, text="■", font=("Segoe UI", 14), fg=color, bg=self.bg
        ).pack(side="left")
        tk.Label(
            frame, text=text, font=("Segoe UI", 10), fg=self.muted, bg=self.bg
        ).pack(side="left", padx=3)

    def update_clock(self):
        now = datetime.now().strftime("%I:%M:%S %p")
        self.time_label.config(text=now)
        self._clock_job = self.root.after(1000, self.update_clock)

    def _on_close(self):
        if self._clock_job is not None:
            self.root.after_cancel(self._clock_job)
            self._clock_job = None
        self.root.destroy()

    def _on_canvas_resize(self, _event):
        if self._current_route:
            self.draw_route(self._current_route)

    def _build_hazard_message(self, data: dict) -> str | None:
        alerts = []
        if data["visibility"] < 4.0:
            alerts.append("LOW VISIBILITY")
        if data["wind"] >= 25:
            alerts.append("STRONG CROSSWINDS")
        if data["actual"] >= 100:
            alerts.append("EXTREME HEAT")
        elif data["feels_like"] <= 5:
            alerts.append("EXTREME COLD")
        if not alerts:
            return None
        return f"⚠  {' • '.join(alerts)} — Reduce speed"

    def load_demo_data(self):
        data = {
            "actual": 45,
            "icon": "🌧️",
            "feels_like": 42,
            "high": 48,
            "low": 36,
            "wind": 14,
            "precip": 70,
            "visibility": 3.5,
            "route": [
                ("rain", 0.25),
                ("clear", 0.20),
                ("snow", 0.30),
                ("wind", 0.15),
                ("rain", 0.10),
            ],
        }
        self.update_display(data)

    def update_display(self, data: dict):
        self.actual_temp_label.config(text=f"{data['actual']}°F")
        self.icon_label.config(text=data["icon"])
        self.feels_label.config(text=f"Feels like {data['feels_like']}°F")
        self.high_low_label.config(text=f"H: {data['high']}°   L: {data['low']}°")

        self.wind_box.config(text=f"{data['wind']} mph")
        self.precip_box.config(text=f"{data['precip']}%")
        self.vis_box.config(text=f"{data['visibility']} mi")

        hazard_msg = self._build_hazard_message(data)
        if hazard_msg:
            self.warning_label.config(text=hazard_msg)
            self.warning_frame.pack(fill="x", expand=True)
        else:
            self.warning_frame.pack_forget()

        self._current_route = data["route"]
        self.draw_route(self._current_route)

    @staticmethod
    def _normalize_segments(segments: list[tuple[str, float]]) -> list[tuple[str, float]]:
        total = sum(max(0.0, ratio) for _, ratio in segments)
        if total <= 0:
            return [("clear", 1.0)]
        return [(cond, max(0.0, ratio) / total) for cond, ratio in segments]

    def draw_route(self, segments: list[tuple[str, float]]):
        self.route_canvas.delete("all")
        width = self.route_canvas.winfo_width()
        if width < 50:
            width = 448

        normalized = self._normalize_segments(segments)
        x = 0.0
        count = len(normalized)

        for idx, (condition, ratio) in enumerate(normalized):
            if idx == count - 1:
                x_end = float(width)
            else:
                x_end = min(float(width), x + width * ratio)

            seg_w = max(1.0, x_end - x)
            color = self.COLORS.get(condition, "#30363d")
            self.route_canvas.create_rectangle(
                x, 12, x + seg_w, 58, fill=color, outline=""
            )
            if seg_w > 55:
                self.route_canvas.create_text(
                    x + seg_w / 2,
                    35,
                    text=condition.upper(),
                    fill="white",
                    font=("Segoe UI", 9, "bold"),
                )
            x += seg_w

        self.route_canvas.create_oval(4, 28, 16, 40, fill="#e6edf3", outline="")
        self.route_canvas.create_oval(
            width - 16, 28, width - 4, 40, fill="#e6edf3", outline=""
        )

    @staticmethod
    def _calc_feels_like(temp_f: int, wind_mph: int, precip_pct: int) -> int:
        if temp_f <= 50 and wind_mph >= 3:
            chill = (
                35.74
                + 0.6215 * temp_f
                - 35.75 * (wind_mph ** 0.16)
                + 0.4275 * temp_f * (wind_mph ** 0.16)
            )
            return round(chill)
        if temp_f >= 80:
            humidity_boost = (precip_pct / 100.0) * random.uniform(2.0, 9.0)
            return round(temp_f + humidity_boost)
        return temp_f + random.randint(-2, 2)

    def randomize_demo(self):
        # (primary_cond, icons, temp_range, wind_range, precip_range, vis_range, route_pool)
        regimes = [
            (
                "clear",
                ["☀️", "🌞"],
                (86, 106),
                (3, 16),
                (0, 15),
                (7.5, 10.0),
                ["clear", "clear", "wind"],
            ),
            (
                "clear",
                ["☀️", "⛅"],
                (62, 82),
                (4, 15),
                (0, 25),
                (7.0, 10.0),
                ["clear", "clear", "rain", "wind"],
            ),
            (
                "rain",
                ["⛈️", "🌧️"],
                (66, 88),
                (14, 34),
                (65, 100),
                (1.2, 5.5),
                ["rain", "rain", "wind", "clear"],
            ),
            (
                "rain",
                ["🌧️", "🌦️"],
                (38, 56),
                (8, 24),
                (50, 95),
                (2.0, 7.0),
                ["rain", "rain", "clear", "wind"],
            ),
            (
                "snow",
                ["❄️", "🌨️"],
                (14, 31),
                (10, 32),
                (55, 100),
                (0.5, 4.0),
                ["snow", "snow", "wind", "clear"],
            ),
            (
                "snow",
                ["🥶", "❄️"],
                (-8, 12),
                (8, 26),
                (15, 65),
                (1.5, 8.5),
                ["snow", "clear", "wind"],
            ),
            (
                "wind",
                ["🌬️", "🌫️"],
                (34, 78),
                (24, 42),
                (0, 40),
                (0.8, 6.5),
                ["wind", "wind", "clear", "rain"],
            ),
        ]

        primary_cond, icons, t_range, w_range, p_range, v_range, pool = random.choice(
            regimes
        )

        actual = random.randint(*t_range)
        wind = random.randint(*w_range)
        precip = random.randint(*p_range)
        visibility = round(random.uniform(*v_range), 1)
        feels_like = self._calc_feels_like(actual, wind, precip)

        span_up = random.randint(2, 10)
        span_down = random.randint(3, 12)
        high = max(actual + random.randint(0, 4), actual + span_up)
        low = min(actual - random.randint(0, 4), actual - span_down)
        if feels_like > high:
            high = feels_like + random.randint(1, 3)
        if feels_like < low:
            low = feels_like - random.randint(1, 3)

        seg_count = random.randint(3, 6)
        raw_weights = [random.uniform(0.15, 0.55) for _ in range(seg_count)]
        total_w = sum(raw_weights)
        segs = [
            (primary_cond if i == 0 else random.choice(pool), w / total_w)
            for i, w in enumerate(raw_weights)
        ]
        random.shuffle(segs)

        data = {
            "actual": actual,
            "icon": random.choice(icons),
            "feels_like": feels_like,
            "high": high,
            "low": low,
            "wind": wind,
            "precip": precip,
            "visibility": visibility,
            "route": segs,
        }
        self.update_display(data)


if __name__ == "__main__":
    root = tk.Tk()
    app = CarWeatherScreen(root)
    root.mainloop()