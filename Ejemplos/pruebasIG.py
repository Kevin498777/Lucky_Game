# interfaz.py

import tkinter as tk
from tkinter import messagebox
from Ejemplos.perro import Perro  # Importamos la clase Perro

class Aplicacion:
    def __init__(self, root):
        self.root = root
        self.root.title("Perro Interactivo")

        self.perro = None

        # Entradas
        tk.Label(root, text="Nombre:").grid(row=0, column=0)
        self.nombre_entry = tk.Entry(root)
        self.nombre_entry.grid(row=0, column=1)

        tk.Label(root, text="Raza:").grid(row=1, column=0)
        self.raza_entry = tk.Entry(root)
        self.raza_entry.grid(row=1, column=1)

        tk.Label(root, text="Edad:").grid(row=2, column=0)
        self.edad_entry = tk.Entry(root)
        self.edad_entry.grid(row=2, column=1)

        # Botones
        tk.Button(root, text="Crear Perro", command=self.crear_perro).grid(row=3, column=0, columnspan=2, pady=10)
        tk.Button(root, text="Ladrar", command=self.ladrar).grid(row=4, column=0)
        tk.Button(root, text="Descripción", command=self.descripcion).grid(row=4, column=1)
        tk.Button(root, text="Cumplir Años", command=self.cumplir_anios).grid(row=5, column=0, columnspan=2, pady=5)

    def crear_perro(self):
        nombre = self.nombre_entry.get()
        raza = self.raza_entry.get()
        try:
            edad = int(self.edad_entry.get())
            self.perro = Perro(nombre, raza, edad)
            messagebox.showinfo("Perro creado", f"{nombre} ha sido creado con éxito.")
        except ValueError:
            messagebox.showerror("Error", "Edad debe ser un número entero.")

    def ladrar(self):
        if self.perro:
            messagebox.showinfo("Ladrido", self.perro.ladrar())
        else:
            messagebox.showwarning("Advertencia", "Primero crea un perro.")

    def descripcion(self):
        if self.perro:
            messagebox.showinfo("Descripción", self.perro.descripcion())
        else:
            messagebox.showwarning("Advertencia", "Primero crea un perro.")

    def cumplir_anios(self):
        if self.perro:
            messagebox.showinfo("Cumpleaños", self.perro.cumplir_anios())
        else:
            messagebox.showwarning("Advertencia", "Primero crea un perro.")

if __name__ == "__main__":
    root = tk.Tk()
    app = Aplicacion(root)
    root.mainloop()
