import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont
from datetime import datetime

# Opens the fuel dashboard from Fuel.py
from Fuel import open_fuel_screen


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


def spaced(text):
    """Letter-spaced text for a techy heading look."""
    return "  ".join(" ".join(word) for word in text.split(" "))


def create_welcome_screen():
    root = tk.Tk()
    root.title("Car Welcome Screen")

    # Full screen (ESC exits the app, F11 toggles full screen)
    root.attributes("-fullscreen", True)

    # Rainforest color palette
    BG_COLOR = "#0d1f1a"
    PANEL = "#143028"
    TEXT_MAIN = "#e8f5e9"
    TEXT_SECONDARY = "#a8d5c0"
    ACCENT = "#7dcea0"
    DIM = "#5d8a76"

    root.configure(bg=BG_COLOR)
    root.bind("<Escape>", lambda event: root.destroy())
    root.bind(
        "<F11>",
        lambda event: root.attributes(
            "-fullscreen", not root.attributes("-fullscreen")
        ),
    )

    # Scale everything to the screen (designed for a 1080 px tall screen)
    S = max(0.7, min(2.0, root.winfo_screenheight() / 1080))
    FAMILY = pick_font(root)

    def font(px, weight="normal"):
        return (FAMILY, -max(8, int(px * S)), weight)

    def sp(px):
        return int(px * S)

    # Exit hint is packed first so it always stays visible at the bottom
    exit_hint = tk.Label(
        root,
        text="PRESS ESC TO EXIT",
        font=font(20),
        fg=DIM,
        bg=BG_COLOR
    )
    exit_hint.pack(side="bottom", pady=sp(20))

    # ======================
    # STARTUP SCREEN
    # ======================
    startup_frame = tk.Frame(root, bg=BG_COLOR)
    startup_frame.pack(expand=True)

    tk.Label(
        startup_frame,
        text=spaced("INITIALIZING SYSTEMS"),
        font=font(60, "bold"),
        fg=TEXT_MAIN,
        bg=BG_COLOR
    ).pack(pady=(sp(40), sp(30)))

    status_label = tk.Label(
        startup_frame,
        text="Checking sensors...",
        font=font(38),
        fg=TEXT_SECONDARY,
        bg=BG_COLOR
    )
    status_label.pack(pady=sp(15))

    progress_label = tk.Label(
        startup_frame,
        text="",
        font=font(28),
        fg=ACCENT,
        bg=BG_COLOR
    )
    progress_label.pack(pady=sp(10))

    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Green.Horizontal.TProgressbar",
        troughcolor=PANEL,
        background=ACCENT,
        thickness=sp(30),
        bordercolor=PANEL,
        lightcolor=ACCENT,
        darkcolor=ACCENT
    )

    loading_bar = ttk.Progressbar(
        startup_frame,
        style="Green.Horizontal.TProgressbar",
        orient="horizontal",
        length=sp(900),
        mode="determinate",
        maximum=100
    )
    loading_bar.pack(pady=sp(30))

    loading_percentage = tk.Label(
        startup_frame,
        text="0%",
        font=font(34, "bold"),
        fg=ACCENT,
        bg=BG_COLOR
    )
    loading_percentage.pack()

    # ======================
    # MAIN WELCOME SCREEN
    # ======================
    welcome_frame = tk.Frame(root, bg=BG_COLOR)

    tk.Label(
        welcome_frame,
        text="●  SYSTEMS ONLINE",
        font=font(22, "bold"),
        fg=ACCENT,
        bg=BG_COLOR
    ).pack(pady=(0, sp(10)))

    welcome_title = tk.Label(
        welcome_frame,
        text="Hi Nick",
        font=font(130, "bold"),
        fg=TEXT_MAIN,
        bg=BG_COLOR
    )
    welcome_title.pack(pady=(sp(10), sp(5)))

    change_frame = tk.Frame(welcome_frame, bg=BG_COLOR)
    change_frame.pack(pady=(0, sp(15)))

    def show_name_entry():
        change_button.pack_forget()
        name_entry.pack(side="left", padx=(0, sp(10)))
        confirm_button.pack(side="left")
        name_entry.focus()

    def update_name():
        new_name = name_entry.get().strip()
        if new_name:
            welcome_title.config(text=f"Hi {new_name}")
            change_button.config(text=f"Not {new_name}?")

        name_entry.pack_forget()
        confirm_button.pack_forget()
        change_button.pack()

    change_button = tk.Button(
        change_frame,
        text="Not Nick?",
        font=font(24),
        fg=DIM,
        bg=BG_COLOR,
        activebackground=BG_COLOR,
        activeforeground=ACCENT,
        relief="flat",
        bd=0,
        cursor="hand2",
        command=show_name_entry
    )
    change_button.pack()

    name_entry = tk.Entry(
        change_frame,
        font=font(30),
        width=14,
        justify="center",
        bg=PANEL,
        fg=TEXT_MAIN,
        insertbackground=TEXT_MAIN,
        relief="flat"
    )
    name_entry.bind("<Return>", lambda event: update_name())

    confirm_button = tk.Button(
        change_frame,
        text="✓",
        font=font(28, "bold"),
        fg=TEXT_MAIN,
        bg="#1a6b4f",
        activebackground="#145a42",
        relief="flat",
        padx=sp(14),
        command=update_name
    )

    tk.Frame(welcome_frame, bg=ACCENT, height=2, width=sp(700)).pack(pady=sp(15))

    tk.Label(
        welcome_frame,
        text=spaced("WELCOME ABOARD"),
        font=font(48, "bold"),
        fg=ACCENT,
        bg=BG_COLOR
    ).pack(pady=(sp(5), sp(8)))

    tk.Label(
        welcome_frame,
        text=spaced("DRIVE SAFE"),
        font=font(34),
        fg=TEXT_SECONDARY,
        bg=BG_COLOR
    ).pack(pady=(0, sp(20)))

    # ======================
    # SEATBELT SECTION
    # ======================
    seatbelt_frame = tk.Frame(welcome_frame, bg=BG_COLOR)
    seatbelt_frame.pack(pady=sp(15))

    seatbelt_status = tk.Label(
        seatbelt_frame,
        text="SEATBELT: NOT FASTENED",
        font=font(38, "bold"),
        fg="#e57373",
        bg=BG_COLOR
    )
    seatbelt_status.pack(pady=sp(5))

    seatbelt_on = tk.BooleanVar(value=False)

    def toggle_seatbelt():
        if seatbelt_on.get():
            seatbelt_on.set(False)
            seatbelt_status.config(
                text="SEATBELT: NOT FASTENED",
                fg="#e57373"
            )
            seatbelt_button.config(
                text="FASTEN SEATBELT",
                bg="#c62828"
            )
        else:
            seatbelt_on.set(True)
            seatbelt_status.config(
                text="SEATBELT: FASTENED ✓",
                fg="#81c784"
            )
            seatbelt_button.config(
                text="UNFASTEN SEATBELT",
                bg="#2e7d32"
            )

    seatbelt_button = tk.Button(
        seatbelt_frame,
        text="FASTEN SEATBELT",
        font=font(28, "bold"),
        bg="#c62828",
        fg="white",
        activebackground="#b71c1c",
        activeforeground="white",
        relief="flat",
        padx=sp(40),
        pady=sp(12),
        cursor="hand2",
        command=toggle_seatbelt
    )
    seatbelt_button.pack(pady=sp(12))

    # ======================
    # FUEL DASHBOARD BUTTON
    # ======================
    def launch_fuel_dashboard():
        try:
            open_fuel_screen(root)
        except Exception as error:
            from tkinter import messagebox
            messagebox.showerror(
                "Could not open Fuel Dashboard",
                f"Something went wrong:\n\n{error}"
            )

    fuel_button = tk.Button(
        welcome_frame,
        text="⛽  FUEL DASHBOARD",
        font=font(32, "bold"),
        fg="white",
        bg="#1a6b4f",
        activebackground="#145a42",
        activeforeground="white",
        relief="flat",
        padx=sp(50),
        pady=sp(18),
        cursor="hand2",
        command=launch_fuel_dashboard
    )
    fuel_button.pack(pady=sp(15))

    # ======================
    # LIVE CLOCK
    # ======================
    time_label = tk.Label(
        welcome_frame,
        text="",
        font=font(34),
        fg=TEXT_SECONDARY,
        bg=BG_COLOR
    )
    time_label.pack(pady=sp(20))

    def update_time():
        current_time = datetime.now().strftime(
            "%A, %B %d  •  %I:%M:%S %p"
        ).upper()
        time_label.config(text=current_time)
        root.after(1000, update_time)

    # ======================
    # STARTUP SEQUENCE
    # ======================
    messages = [
        ("Checking sensors...", "Engine • Brakes • Tires"),
        ("Verifying safety systems...", "Airbags • ABS • Stability Control"),
        ("Scanning environment...", "Cameras • Radar • Proximity Sensors"),
        ("Preparing driver assistance...", "Lane Keep • Adaptive Cruise"),
        ("All systems ready", "Your drive will be as safe as possible")
    ]

    def run_startup(index=0):
        if index < len(messages):
            main_text, sub_text = messages[index]
            status_label.config(text=main_text)
            progress_label.config(text=sub_text)

            start_value = index * 20
            end_value = (index + 1) * 20

            def animate_progress(value=start_value):
                if value <= end_value:
                    loading_bar["value"] = value
                    loading_percentage.config(text=f"{value}%")
                    root.after(
                        25,
                        lambda: animate_progress(value + 1)
                    )
                else:
                    root.after(200, lambda: run_startup(index + 1))

            animate_progress()
        else:
            startup_frame.pack_forget()
            welcome_frame.pack(expand=True)
            update_time()

    run_startup()
    root.mainloop()


if __name__ == "__main__":
    create_welcome_screen()