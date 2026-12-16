import tkinter as tk
from tkinter import ttk, font

class CarMusicGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Car Music System")
        self.root.geometry("480x640")
        self.root.configure(bg="#0f0f0f")
        self.root.resizable(False, False)

        # State
        self.volume = 15
        self.max_volume = 35
        self.is_playing = False
        self.current_station = None

        self.stations = {
            "1": {"name": "Highway Hits FM", "genre": "Pop"},
            "2": {"name": "Road Rock 101", "genre": "Rock"},
            "3": {"name": "Cruise Control Country", "genre": "Country"},
            "4": {"name": "Night Drive Jazz", "genre": "Jazz"},
            "5": {"name": "Bass Lane Hip-Hop", "genre": "Hip-Hop"},
            "6": {"name": "Chill Wave Radio", "genre": "Electronic"},
            "7": {"name": "Classic Vinyl AM", "genre": "Classic Rock"},
            "8": {"name": "Morning Classical", "genre": "Classical"},
        }

        self.setup_ui()

    def setup_ui(self):
        # Title
        title = tk.Label(
            self.root, text="🚗  CAR AUDIO",
            font=("Segoe UI", 18, "bold"),
            fg="#ffffff", bg="#0f0f0f"
        )
        title.pack(pady=(20, 10))

        # Now Playing Card
        self.card = tk.Frame(self.root, bg="#1a1a1a", padx=20, pady=15)
        self.card.pack(fill="x", padx=20, pady=10)

        self.station_label = tk.Label(
            self.card, text="No station selected",
            font=("Segoe UI", 16, "bold"),
            fg="#ffffff", bg="#1a1a1a"
        )
        self.station_label.pack(anchor="w")

        self.genre_label = tk.Label(
            self.card, text="",
            font=("Segoe UI", 12),
            fg="#aaaaaa", bg="#1a1a1a"
        )
        self.genre_label.pack(anchor="w", pady=(2, 8))

        self.status_label = tk.Label(
            self.card, text="⏸  PAUSED",
            font=("Segoe UI", 13),
            fg="#ffcc00", bg="#1a1a1a"
        )
        self.status_label.pack(anchor="w")

        # Volume Display
        vol_frame = tk.Frame(self.root, bg="#0f0f0f")
        vol_frame.pack(pady=15)

        tk.Label(
            vol_frame, text="VOLUME",
            font=("Segoe UI", 10),
            fg="#888888", bg="#0f0f0f"
        ).pack()

        self.volume_label = tk.Label(
            vol_frame, text=f"{self.volume}",
            font=("Segoe UI", 28, "bold"),
            fg="#00ff99", bg="#0f0f0f"
        )
        self.volume_label.pack()

        self.volume_bar = tk.Canvas(
            vol_frame, width=300, height=12,
            bg="#222222", highlightthickness=0
        )
        self.volume_bar.pack(pady=5)
        self.update_volume_bar()

        # Volume Wheel Buttons
        wheel_frame = tk.Frame(self.root, bg="#0f0f0f")
        wheel_frame.pack(pady=5)

        self.btn_vol_down = tk.Button(
            wheel_frame, text="−",
            font=("Segoe UI", 18, "bold"),
            width=4, height=1,
            bg="#333333", fg="white",
            activebackground="#555555",
            relief="flat",
            command=self.volume_down
        )
        self.btn_vol_down.pack(side="left", padx=15)

        tk.Label(
            wheel_frame, text="VOLUME WHEEL",
            font=("Segoe UI", 9),
            fg="#666666", bg="#0f0f0f"
        ).pack(side="left")

        self.btn_vol_up = tk.Button(
            wheel_frame, text="+",
            font=("Segoe UI", 18, "bold"),
            width=4, height=1,
            bg="#333333", fg="white",
            activebackground="#555555",
            relief="flat",
            command=self.volume_up
        )
        self.btn_vol_up.pack(side="left", padx=15)

        # Play / Pause Button
        self.play_btn = tk.Button(
            self.root, text="▶  PLAY",
            font=("Segoe UI", 14, "bold"),
            width=18, height=2,
            bg="#00aa66", fg="white",
            activebackground="#00cc77",
            relief="flat",
            command=self.toggle_play
        )
        self.play_btn.pack(pady=15)

        # Station Buttons
        stations_label = tk.Label(
            self.root, text="RADIO STATIONS",
            font=("Segoe UI", 11),
            fg="#888888", bg="#0f0f0f"
        )
        stations_label.pack(pady=(10, 5))

        stations_frame = tk.Frame(self.root, bg="#0f0f0f")
        stations_frame.pack(padx=20)

        # Create 2 columns of station buttons
        for i, (num, station) in enumerate(self.stations.items()):
            row = i // 2
            col = i % 2

            btn = tk.Button(
                stations_frame,
                text=f"{num}. {station['name']}\n{station['genre']}",
                font=("Segoe UI", 9),
                width=22, height=2,
                bg="#222222", fg="white",
                activebackground="#3a3a3a",
                relief="flat",
                justify="left",
                command=lambda n=num: self.select_station(n)
            )
            btn.grid(row=row, column=col, padx=6, pady=5)

    def select_station(self, num):
        self.current_station = self.stations[num]
        self.is_playing = True
        self.update_display()

    def toggle_play(self):
        if self.current_station is None:
            return
        self.is_playing = not self.is_playing
        self.update_display()

    def volume_up(self):
        if self.volume < self.max_volume:
            self.volume += 1
            self.update_volume_bar()

    def volume_down(self):
        if self.volume > 0:
            self.volume -= 1
            self.update_volume_bar()

    def update_volume_bar(self):
        self.volume_label.config(text=str(self.volume))
        self.volume_bar.delete("all")
        # Draw the filled part
        width = int((self.volume / self.max_volume) * 300)
        self.volume_bar.create_rectangle(0, 0, width, 12, fill="#00ff99", outline="")

    def update_display(self):
        if self.current_station:
            self.station_label.config(text=self.current_station["name"])
            self.genre_label.config(text=self.current_station["genre"])
        else:
            self.station_label.config(text="No station selected")
            self.genre_label.config(text="")

        if self.is_playing:
            self.status_label.config(text="▶  PLAYING", fg="#00ff99")
            self.play_btn.config(text="⏸  PAUSE", bg="#cc4444", activebackground="#ee5555")
        else:
            self.status_label.config(text="⏸  PAUSED", fg="#ffcc00")
            self.play_btn.config(text="▶  PLAY", bg="#00aa66", activebackground="#00cc77")


if __name__ == "__main__":
    root = tk.Tk()
    app = CarMusicGUI(root)
    root.mainloop()