import tkinter as tk
from tkinter import ttk
from datetime import datetime

# Opens the fuel dashboard from Fuel.py
from Fuel import open_fuel_screen


def create_welcome_screen():
    root = tk.Tk()
    root.title("Car Welcome Screen")

    # Window size and centering
    window_width = 900
    window_height = 650
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")

    # Rainforest color palette
    BG_COLOR = "#0d1f1a"
    TEXT_MAIN = "#e8f5e9"
    TEXT_SECONDARY = "#a8d5c0"
    ACCENT = "#7dcea0"

    root.configure(bg=BG_COLOR)
    root.bind("<Escape>", lambda event: root.destroy())
    root.resizable(True, True)

    # ======================
    # STARTUP SCREEN
    # ======================
    startup_frame = tk.Frame(root, bg=BG_COLOR)
    startup_frame.pack(expand=True)

    tk.Label(
        startup_frame,
        text="Initializing Systems",
        font=("Helvetica", 32, "bold"),
        fg=TEXT_MAIN,
        bg=BG_COLOR
    ).pack(pady=(80, 20))

    status_label = tk.Label(
        startup_frame,
        text="Checking sensors...",
        font=("Helvetica", 18),
        fg=TEXT_SECONDARY,
        bg=BG_COLOR
    )
    status_label.pack(pady=15)

    progress_label = tk.Label(
        startup_frame,
        text="",
        font=("Helvetica", 14),
        fg=ACCENT,
        bg=BG_COLOR
    )
    progress_label.pack(pady=10)

    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Green.Horizontal.TProgressbar",
        troughcolor="#143028",
        background=ACCENT,
        thickness=18,
        bordercolor="#143028",
        lightcolor=ACCENT,
        darkcolor=ACCENT
    )

    loading_bar = ttk.Progressbar(
        startup_frame,
        style="Green.Horizontal.TProgressbar",
        orient="horizontal",
        length=450,
        mode="determinate",
        maximum=100
    )
    loading_bar.pack(pady=25)

    loading_percentage = tk.Label(
        startup_frame,
        text="0%",
        font=("Helvetica", 14, "bold"),
        fg=ACCENT,
        bg=BG_COLOR
    )
    loading_percentage.pack()

    # ======================
    # MAIN WELCOME SCREEN
    # ======================
    welcome_frame = tk.Frame(root, bg=BG_COLOR)

    welcome_title = tk.Label(
        welcome_frame,
        text="Hi Nick",
        font=("Helvetica", 48, "bold"),
        fg=TEXT_MAIN,
        bg=BG_COLOR
    )
    welcome_title.pack(pady=(40, 5))

    change_frame = tk.Frame(welcome_frame, bg=BG_COLOR)
    change_frame.pack(pady=(0, 15))

    def show_name_entry():
        change_button.pack_forget()
        name_entry.pack(side="left", padx=(0, 8))
        confirm_button.pack(side="left")
        name_entry.focus()

    def update_name():
        new_name = name_entry.get().strip()
        if new_name:
            welcome_title.config(text=f"Hi {new_name}")

        name_entry.pack_forget()
        confirm_button.pack_forget()
        change_button.pack()

    change_button = tk.Button(
        change_frame,
        text="Not Nick?",
        font=("Helvetica", 11),
        fg="#5d8a76",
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
        font=("Helvetica", 14),
        width=14,
        justify="center",
        bg="#143028",
        fg=TEXT_MAIN,
        insertbackground=TEXT_MAIN,
        relief="flat"
    )

    confirm_button = tk.Button(
        change_frame,
        text="✓",
        font=("Helvetica", 12, "bold"),
        fg=TEXT_MAIN,
        bg="#1a6b4f",
        activebackground="#145a42",
        relief="flat",
        padx=8,
        command=update_name
    )

    tk.Label(
        welcome_frame,
        text="Welcome Aboard",
        font=("Helvetica", 22),
        fg=ACCENT,
        bg=BG_COLOR
    ).pack(pady=(0, 8))

    tk.Label(
        welcome_frame,
        text="Drive Safe",
        font=("Helvetica", 18),
        fg=TEXT_SECONDARY,
        bg=BG_COLOR
    ).pack(pady=(0, 20))

    # ======================
    # SEATBELT SECTION
    # ======================
    seatbelt_frame = tk.Frame(welcome_frame, bg=BG_COLOR)
    seatbelt_frame.pack(pady=15)

    seatbelt_status = tk.Label(
        seatbelt_frame,
        text="Seatbelt: Not Fastened",
        font=("Helvetica", 18, "bold"),
        fg="#e57373",
        bg=BG_COLOR
    )
    seatbelt_status.pack(pady=5)

    seatbelt_on = tk.BooleanVar(value=False)

    def toggle_seatbelt():
        if seatbelt_on.get():
            seatbelt_on.set(False)
            seatbelt_status.config(
                text="Seatbelt: Not Fastened",
                fg="#e57373"
            )
            seatbelt_button.config(
                text="Fasten Seatbelt",
                bg="#c62828"
            )
        else:
            seatbelt_on.set(True)
            seatbelt_status.config(
                text="Seatbelt: Fastened ✓",
                fg="#81c784"
            )
            seatbelt_button.config(
                text="Unfasten Seatbelt",
                bg="#2e7d32"
            )

    seatbelt_button = tk.Button(
        seatbelt_frame,
        text="Fasten Seatbelt",
        font=("Helvetica", 14, "bold"),
        bg="#c62828",
        fg="white",
        activebackground="#b71c1c",
        activeforeground="white",
        relief="flat",
        padx=20,
        pady=6,
        command=toggle_seatbelt
    )
    seatbelt_button.pack(pady=10)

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
        text="⛽  Fuel Dashboard",
        font=("Helvetica", 16, "bold"),
        fg="white",
        bg="#1a6b4f",
        activebackground="#145a42",
        activeforeground="white",
        relief="flat",
        padx=25,
        pady=12,
        cursor="hand2",
        command=launch_fuel_dashboard
    )
    fuel_button.pack(pady=12)

    # ======================
    # LIVE CLOCK
    # ======================
    time_label = tk.Label(
        welcome_frame,
        text="",
        font=("Helvetica", 18),
        fg=TEXT_SECONDARY,
        bg=BG_COLOR
    )
    time_label.pack(pady=20)

    def update_time():
        current_time = datetime.now().strftime(
            "%A, %B %d  •  %I:%M:%S %p"
        )
        time_label.config(text=current_time)
        root.after(1000, update_time)

    exit_hint = tk.Label(
        root,
        text="Press ESC to exit",
        font=("Helvetica", 11),
        fg="#5d8a76",
        bg=BG_COLOR
    )
    exit_hint.pack(side="bottom", pady=15)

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
