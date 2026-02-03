import tkinter as tk
from tkinter import font, simpledialog
import math
import pygame
import os

class TombolaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tombola")
        self.attributes('-fullscreen', True)
        
        pygame.mixer.init()

        # --- Stanje aplikacije ---
        self.is_fullscreen = True
        self.round_number = 1
        self.selected_numbers = set()
        self.drawn_numbers_history = []
        self.overlay_window = None
        self.line_prize = ""
        self.main_prize = ""

        # --- Povezivanje tastera ---
        self.bind('<Escape>', self.exit_fullscreen)
        self.bind('<F11>', self.toggle_fullscreen)

        # --- Definicije ---
        self.COLOR_DEFAULT = 'SystemButtonFace'
        self.COLOR_SELECTED = '#2ECC71'
        self.MAIN_FONT_FAMILY = "Helvetica"

        # --- Glavni raspored u 3 kolone ---
        left_column = tk.Frame(self, bg='#F0F0F0')
        left_column.pack(side=tk.LEFT, fill=tk.Y, padx=40, pady=10)
        
        middle_column = tk.Frame(self, bg='#F0F0F0')
        middle_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        right_column = tk.Frame(self, width=450, padx=10, bg='#F0F0F0')
        right_column.pack(side=tk.RIGHT, fill=tk.Y)
        right_column.pack_propagate(False)
        
        self._create_number_grid(left_column)
        self._create_history_panel(middle_column)
        self._create_info_panel(right_column)

        self.after(100, self.ask_for_prizes)

    def _create_number_grid(self, parent):
        numbers_frame = tk.Frame(parent, bg='#F0F0F0')
        numbers_frame.pack(anchor='n')
        self.number_buttons = {}
        for i in range(1, 91):
            btn = tk.Button(numbers_frame, text=str(i), width=3, height=1 ,
                            font=(self.MAIN_FONT_FAMILY, 34, 'bold'), relief='groove',
                            command=lambda num=i: self.toggle_number(num))
            row, col = (i - 1) // 10, (i - 1) % 10
            btn.grid(row=row, column=col, padx=2, pady=2)
            self.number_buttons[i] = btn
        
        # --- NOVO: Labela za prikaz broja kola ---
        self.round_label = tk.Label(parent, text=f"Kolo: {self.round_number}", font=(self.MAIN_FONT_FAMILY, 32, "bold"), bg='#F0F0F0', pady=20)
        self.round_label.pack(anchor='n')


    def _create_history_panel(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)
        history_frame = tk.Frame(parent, bg='#F0F0F0')
        history_frame.grid(row=0, column=0)
        tk.Label(history_frame, text="Izvučeni brojevi:", font=(self.MAIN_FONT_FAMILY, 20, "bold"), bg='#F0F0F0').pack()
        self.history_label = tk.Label(history_frame, text="", font=(self.MAIN_FONT_FAMILY, 20, "bold"), 
                                      bg='#F0F0F0', justify='left', wraplength=400)
        self.history_label.pack()

    def _create_info_panel(self, parent):
        prize_frame = tk.Frame(parent, bg='#F0F0F0', pady=10)
        prize_frame.pack(anchor='n', fill='x', pady=10)
        prize_font = (self.MAIN_FONT_FAMILY, 32, "bold")
        tk.Label(prize_frame, text="Nagrade:", font=prize_font, bg='#F0F0F0').pack()
        self.line_prize_label = tk.Label(prize_frame, text="Linija: -", font=prize_font, bg='#F0F0F0', fg='#3498DB')
        self.line_prize_label.pack()
        self.main_prize_label = tk.Label(prize_frame, text="Glavna: -", font=prize_font, bg='#F0F0F0', fg='#2ECC71')
        self.main_prize_label.pack()

        tk.Label(parent, text="IZVUČENI BROJ:", font=(self.MAIN_FONT_FAMILY, 40, "bold"), bg='#F0F0F0').pack(pady=(15, 0))
        self.last_drawn_label = tk.Label(parent, text="-", font=(self.MAIN_FONT_FAMILY, 200, "bold"), bg='#F0F0F0')
        self.last_drawn_label.pack()
        self.previous_numbers_label = tk.Label(parent, text="", font=(self.MAIN_FONT_FAMILY, 50, "bold"), bg='#F0F0F0', fg='grey')
        self.previous_numbers_label.pack(pady=(0, 10))

        bottom_frame = tk.Frame(parent, bg='#F0F0F0')
        bottom_frame.pack(side=tk.BOTTOM, fill='x', pady=4)
        
        self.drawn_count_label = tk.Label(bottom_frame, text="Ukupno: 0 / 90", font=(self.MAIN_FONT_FAMILY, 40, "bold"), bg='#F0F0F0')
        self.drawn_count_label.pack(pady=10)

        btn_font = (self.MAIN_FONT_FAMILY, 16, "bold")
        bingo_button = tk.Button(bottom_frame, text="GLAVNA NAGRADA", font=btn_font, command=lambda: self.show_overlay("GLAVNA NAGRADA", self.main_prize), bg='#2ECC71', fg='white', pady=10)
        bingo_button.pack(fill='x', pady=5)
        linija_button = tk.Button(bottom_frame, text="LINIJA", font=btn_font, command=lambda: self.show_overlay("LINIJA", self.line_prize), bg='#3498DB', fg='white', pady=10)
        linija_button.pack(fill='x', pady=5)
        reset_button = tk.Button(bottom_frame, text="RESET KOLO", font=btn_font, command=self.reset_game, bg='#E74C3C', fg='white', pady=10)
        reset_button.pack(fill='x', pady=5)

    def toggle_number(self, num):
        if num in self.selected_numbers:
            self.selected_numbers.remove(num)
            if num in self.drawn_numbers_history:
                self.drawn_numbers_history.remove(num)
            self.number_buttons[num].config(bg=self.COLOR_DEFAULT, fg='black')
        else:
            self.selected_numbers.add(num)
            self.drawn_numbers_history.append(num)
            self.number_buttons[num].config(bg=self.COLOR_SELECTED, fg='black')
            self.last_drawn_label.config(text=str(num))
            self.play_sound(num)
        self.update_displays()

    def play_sound(self, number):
        """Pušta zvuk za izvučeni broj iz 'assets/sounds' foldera."""
        sound_file = os.path.join("assets", "sounds", f"{number}.mp3")
        if os.path.exists(sound_file):
            try:
                pygame.mixer.music.load(sound_file)
                pygame.mixer.music.play()
            except pygame.error as e:
                print(f"Greška pri puštanju zvuka: {e}")
        else:
            print(f"Upozorenje: Audio fajl '{sound_file}' nije pronađen.")

    def update_displays(self):
        self.drawn_count_label.config(text=f"Ukupno: {len(self.selected_numbers)} / 90")
        previous_text = ""
        if len(self.drawn_numbers_history) > 1:
            start_index = max(0, len(self.drawn_numbers_history) - 4)
            end_index = len(self.drawn_numbers_history) - 1
            previous_numbers = self.drawn_numbers_history[start_index:end_index]
            previous_text = "   ".join(map(str, previous_numbers))
        self.previous_numbers_label.config(text=previous_text)
        history_str = ", ".join(map(str, self.drawn_numbers_history))
        self.history_label.config(text=history_str)
    
    def reset_game(self):
        self.round_number += 1
        
        # --- NOVO: Ažuriranje labele sa brojem kola ---
        self.round_label.config(text=f"Kolo: {self.round_number}")
        
        for num in self.selected_numbers:
            self.number_buttons[num].config(bg=self.COLOR_DEFAULT, fg='black')
        
        self.selected_numbers.clear()
        self.drawn_numbers_history.clear()
        
        self.last_drawn_label.config(text="-")
        self.update_displays()
        self.ask_for_prizes()

    def ask_for_prizes(self):
        line_prize_amount = simpledialog.askstring("Nagrada", "Unesite iznos za LINIJU:", parent=self)
        if line_prize_amount and line_prize_amount.strip():
            self.line_prize = line_prize_amount.strip()
            self.line_prize_label.config(text=f"Linija: {self.line_prize} din")
        else:
            self.line_prize = ""; self.line_prize_label.config(text="Linija: Nije uneta")
        main_prize_amount = simpledialog.askstring("Nagrada", "Unesite iznos za glavnu nagradu:", parent=self)
        if main_prize_amount and main_prize_amount.strip():
            self.main_prize = main_prize_amount.strip()
            self.main_prize_label.config(text=f"Glavna : {self.main_prize} din")
        else:
            self.main_prize = ""; self.main_prize_label.config(text="Glavna: Nije uneta")

    def toggle_fullscreen(self, event=None):
        self.is_fullscreen = not self.is_fullscreen; self.attributes("-fullscreen", self.is_fullscreen)
    def exit_fullscreen(self, event=None):
        if self.is_fullscreen: self.toggle_fullscreen()
    def show_overlay(self, title, prize):
        if self.overlay_window is not None: return
        self.overlay_window = tk.Toplevel(self)
        self.overlay_window.attributes('-fullscreen', True); self.overlay_window.attributes('-alpha', 0.85)
        self.overlay_window.configure(bg='black'); self.overlay_window.overrideredirect(True)
        self.overlay_window.attributes('-topmost', True)
        canvas = tk.Canvas(self.overlay_window, bg='black', highlightthickness=0); canvas.pack(fill="both", expand=True)
        display_text = title
        if prize: display_text += f"\n{prize} din"
        text_item = canvas.create_text(self.winfo_screenwidth() / 2, self.winfo_screenheight() / 2, text=display_text, fill="#FFD700", justify=tk.CENTER, font=(self.MAIN_FONT_FAMILY, 150, "bold italic"))
        self.animate_text(canvas, text_item, 0)
        self.overlay_window.bind("<Key>", self.destroy_overlay); self.overlay_window.bind("<Button-1>", self.destroy_overlay)
    def animate_text(self, canvas, item, angle):
        if self.overlay_window is None: return
        scale = 1 + 0.2 * math.sin(math.radians(angle)); base_size = 120 if '\n' in canvas.itemcget(item, "text") else 150
        new_size = int(base_size * scale); canvas.itemconfig(item, font=(self.MAIN_FONT_FAMILY, new_size, "bold italic"))
        self.after(25, self.animate_text, canvas, item, angle + 3)
    def destroy_overlay(self, event=None):
        if self.overlay_window is not None: self.overlay_window.destroy(); self.overlay_window = None

if __name__ == "__main__":
    app = TombolaApp()
    app.mainloop()
