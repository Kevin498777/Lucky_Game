import tkinter as tk
from tkinter import scrolledtext

class DataBoxApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DataBox con Scroll")
        self.root.geometry("500x300")

        # Área de texto con scroll
        self.text_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Arial", 12))
        self.text_area.pack(fill=tk.BOTH, expand=True)

        # Botón para iniciar la simulación
        self.btn_start = tk.Button(root, text="Iniciar", command=self.start_logging)
        self.btn_start.pack()

        self.running = False
        self.counter = 0

    def log_message(self, msg):
        self.text_area.insert(tk.END, msg + "\n")
        self.text_area.see(tk.END)  # Auto-scroll al final

    def start_logging(self):
        self.running = True
        self.generate_message()

    def generate_message(self):
        if self.running:
            self.counter += 1
            self.log_message(f"Hola Mundo {self.counter}")
            # Llama de nuevo dentro de 1000 ms (1 segundo)
            self.root.after(1000, self.generate_message)

if __name__ == "__main__":
    root = tk.Tk()
    app = DataBoxApp(root)
    root.mainloop()
