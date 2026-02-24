import sys
import tkinter as tk
from tkinter import ttk, messagebox

class Rotor:
    def __init__(self, alphabet, wiring, notch):
        self.alphabet = alphabet
        self.n = len(alphabet)
        self.position = 0
        self.notch = self.alphabet.find(notch)
        self.wiring_forward = [self.alphabet.find(c) for c in wiring]
        self.wiring_backward = [0] * self.n
        for i in range(self.n):
            self.wiring_backward[self.wiring_forward[i]] = i

    def forward(self, signal):
        shift_signal = (signal + self.position) % self.n
        shifted_out = self.wiring_forward[shift_signal]
        out = (shifted_out - self.position) % self.n
        return out

    def backward(self, signal):
        shift_signal = (signal + self.position) % self.n
        shifted_out = self.wiring_backward[shift_signal]
        out = (shifted_out - self.position) % self.n
        return out

class Reflector:
    def __init__(self, alphabet, wiring):
        self.alphabet = alphabet
        self.n = len(alphabet)
        self.reflect_map = [self.alphabet.find(c) for c in wiring]

    def reflect(self, signal):
        return self.reflect_map[signal]

class Plugboard:
    def __init__(self, alphabet, pairs):
        self.alphabet = alphabet
        self.n = len(alphabet)
        self.map = list(range(self.n))
        for pair in pairs:
            a = self.alphabet.find(pair[0])
            b = self.alphabet.find(pair[1])
            self.map[a] = b
            self.map[b] = a

    def process(self, signal):
        return self.map[signal]

class Enigma:
    def __init__(self, alphabet, left_rotor, middle_rotor, right_rotor, reflector, plugboard, key):
        self.alphabet = alphabet
        self.n = len(alphabet)
        self.left = left_rotor
        self.middle = middle_rotor
        self.right = right_rotor
        self.reflector = reflector
        self.plugboard = plugboard
        self.set_key(key)

    def set_key(self, key):
        self.left.position = self.alphabet.find(key[0])
        self.middle.position = self.alphabet.find(key[1])
        self.right.position = self.alphabet.find(key[2])

    def encrypt_letter(self, letter):
        # Rotate rotors
        turn_middle = (self.right.position == self.right.notch)
        turn_left = (self.middle.position == self.middle.notch)
        self.right.position = (self.right.position + 1) % self.n
        if turn_middle:
            self.middle.position = (self.middle.position + 1) % self.n
            if turn_left:
                self.left.position = (self.left.position + 1) % self.n

        # Encrypt
        signal = self.alphabet.find(letter)
        signal = self.plugboard.process(signal)
        signal = self.right.forward(signal)
        signal = self.middle.forward(signal)
        signal = self.left.forward(signal)
        signal = self.reflector.reflect(signal)
        signal = self.left.backward(signal)
        signal = self.middle.backward(signal)
        signal = self.right.backward(signal)
        signal = self.plugboard.process(signal)
        return self.alphabet[signal]

    def encrypt(self, message):
        ciphertext = ''
        for c in message:
            if c in self.alphabet:
                ciphertext += self.encrypt_letter(c)
            else:
                ciphertext += c
        return ciphertext

# Configurations
alphabet_en = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
rotor1_en = 'EKMFLGDQVZNTOWYHXUSPAIBRCJ'  # Rotor I
notch1_en = 'Q'
rotor2_en = 'AJDKSIRUXBLHWTMCQGZNPYFVOE'  # Rotor II
notch2_en = 'E'
rotor3_en = 'BDFHJLCPRTXVZNYEIWGAKMUSQO'  # Rotor III
notch3_en = 'V'
reflector_en = 'YRUHQSLDPXNGOKMIEBFZCWVJAT'  # Reflector B

alphabet_ru = 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ'
rotor1_ru = 'ЪЕКПЩЛУОЙНТХИЬЧЁШАЮМСВРФГЭДЫЯЗЦБЖ'  # Custom Rotor I for Russian
notch1_ru = 'М'
rotor2_ru = 'ЯЩЖЦМАУОЕИЬСРЫПХНБЭТЮКШЛВГЙЧЁДЗФЪ'  # Custom Rotor II
notch2_ru = 'У'
rotor3_ru = 'ЭХМИТЫБАОГЪЙДФПСЖРЧВЬЮЦШЕКЩУЯЗЛЁН'  # Custom Rotor III
notch3_ru = 'М'
reflector_ru = 'БАЦЕНГТРЩЙИЛКСДЭЪЖМЁЬЧЯВФЫЗПШУОЮХ'  # Custom Reflector

class EnigmaGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Симулятор Энигмы")
        self.root.geometry("600x400")

        self.lang_var = tk.StringVar(value="en")
        self.key_var = tk.StringVar()
        self.message_var = tk.StringVar()
        self.output_var = tk.StringVar()

        # Language selection
        lang_frame = ttk.Frame(root)
        lang_frame.pack(pady=10)
        ttk.Label(lang_frame, text="Язык:").pack(side=tk.LEFT)
        ttk.Radiobutton(lang_frame, text="English", variable=self.lang_var, value="en").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(lang_frame, text="Русский", variable=self.lang_var, value="ru").pack(side=tk.LEFT)

        # Key input
        key_frame = ttk.Frame(root)
        key_frame.pack(pady=10)
        ttk.Label(key_frame, text="Ключ (3 буквы):").pack(side=tk.LEFT)
        ttk.Entry(key_frame, textvariable=self.key_var, width=5).pack(side=tk.LEFT, padx=10)

        # Message input
        message_frame = ttk.Frame(root)
        message_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        ttk.Label(message_frame, text="Сообщение:").pack(anchor=tk.W)
        self.message_text = tk.Text(message_frame, height=5, width=70)
        self.message_text.pack(fill=tk.BOTH, expand=True)

        # Buttons
        button_frame = ttk.Frame(root)
        button_frame.pack(pady=10)
        ttk.Button(button_frame, text="Зашифровать", command=self.encrypt).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Расшифровать", command=self.decrypt).pack(side=tk.LEFT, padx=10)

        # Output
        output_frame = ttk.Frame(root)
        output_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        ttk.Label(output_frame, text="Результат:").pack(anchor=tk.W)
        self.output_text = tk.Text(output_frame, height=5, width=70)
        self.output_text.pack(fill=tk.BOTH, expand=True)

    def get_enigma(self):
        lang = self.lang_var.get()
        if lang == 'en':
            alphabet = alphabet_en
            left_rotor = Rotor(alphabet, rotor1_en, notch1_en)
            middle_rotor = Rotor(alphabet, rotor2_en, notch2_en)
            right_rotor = Rotor(alphabet, rotor3_en, notch3_en)
            reflector = Reflector(alphabet, reflector_en)
        elif lang == 'ru':
            alphabet = alphabet_ru
            left_rotor = Rotor(alphabet, rotor1_ru, notch1_ru)
            middle_rotor = Rotor(alphabet, rotor2_ru, notch2_ru)
            right_rotor = Rotor(alphabet, rotor3_ru, notch3_ru)
            reflector = Reflector(alphabet, reflector_ru)
        else:
            raise ValueError("Неверный язык")

        plugboard = Plugboard(alphabet, [])  # Без подключений
        key = self.key_var.get().upper()
        if len(key) != 3 or any(c not in alphabet for c in key):
            raise ValueError("Неверный ключ")

        return Enigma(alphabet, left_rotor, middle_rotor, right_rotor, reflector, plugboard, key), alphabet

    def encrypt(self):
        try:
            enigma, alphabet = self.get_enigma()
            message = self.message_text.get("1.0", tk.END).strip().upper()
            ciphertext = enigma.encrypt(message)
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, ciphertext)
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))

    def decrypt(self):
        try:
            enigma, alphabet = self.get_enigma()
            ciphertext = self.message_text.get("1.0", tk.END).strip().upper()
            plaintext = enigma.encrypt(ciphertext)  # Шифрование симметрично
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, plaintext)
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = EnigmaGUI(root)
    root.mainloop()