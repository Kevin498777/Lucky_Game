import tkinter as tk
from tkinter import messagebox
from Game import Personaje  # Asegúrate que Game.py exista

class LoginVentana:
    def __init__(self, root):
        self.root = root
        self.root.title("Inicio de Juego")
        self.root.geometry("400x200")
        # Etiqueta
        self.label = tk.Label(root, text="Asigna un nombre a tu personaje:", font=("Arial", 12))
        self.label.place(x=50, y=40)
        # Entrada
        self.nombre_entry = tk.Entry(root, font=("Arial", 12), width=25)
        self.nombre_entry.place(x=50, y=80)
        # Botón
        self.boton_aceptar = tk.Button(root, text="Aceptar", font=("Arial", 12), command=self.abrir_ventana_principal)
        self.boton_aceptar.place(x=160, y=120)

    def abrir_ventana_principal(self):
        nombre = self.nombre_entry.get().strip()
        if not nombre:
            messagebox.showerror("Error", "Por favor, asigna un nombre a tu personaje.")
            return
        # Opcional: puedes guardar el nombre si lo necesitas global o pasarlo a otra clase
        # Ocultar ventana de login
        self.root.withdraw()
        # Abrir ventana principal
        ventana_principal = tk.Toplevel()
        app = VentanaPrincipal(ventana_principal, nombre)

class VentanaPrincipal:
    def __init__(self, ventana, nombre_personaje):
        self.ventana = ventana
        self.ventana.title("Elementary Lucky")
        self.ventana.geometry("600x800") # x600 <> || y800 ^
        
        # Crear el canvas (ancho x alto)
        canvas = tk.Canvas(ventana, width=600, height=800, bg="white")
        canvas.pack()
        # Dibujar un rectángulo (x1, y1, x2, y2)
        #Principales
        rect1 = canvas.create_rectangle(0, 50, 600, 0, fill="blue")
        rect2 = canvas.create_rectangle(0, 450, 600, 50, fill="green")
        rect3 = canvas.create_rectangle(0, 800, 600, 450, fill="red")
        #Secundarios
        rect2_1 = canvas.create_rectangle(0, 50, 200, 450, fill="skyblue")
        rect2_2 = canvas.create_rectangle(200, 50, 400, 450, fill="lightgreen")
        rect2_3 = canvas.create_rectangle(400, 50, 600, 450, fill="orange")
        #Tercearios
        rect3_1 = canvas.create_rectangle(0, 400, 600, 450, fill="khaki")
        rect3_2 = canvas.create_rectangle(0, 450, 600, 800, fill="orchid")       
        
        # Etiquetas
        self.label = tk.Label(ventana, text="Elementary Lucky", font=("Arial", 14))
        self.label.place(x=200, y=0)
        # Botones
        self.boton_opciones = tk.Button(ventana, text="Opciones", font=("Arial", 12), command=self.opciones)
        self.boton_opciones.place(x=0, y=0)
        self.salir = tk.Button(ventana, text="Salir", font=("Arial", 12), command=self.salir)
        self.salir.place(x=550, y=0)
        



    #Funciones
    def salir(self):
        messagebox.Message("👋 ¡Gracias por jugar!")
        self.ventana.destroy()
    def opciones(self):
        print()#Por el momento este boton no hace nada
        
if __name__ == "__main__":
    root = tk.Tk()
    app_login = LoginVentana(root)
    root.mainloop()





