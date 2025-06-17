import tkinter as tk

ventana = tk.Tk()
ventana.title("Ejemplo Canvas")
ventana.geometry("400x300")

# Crear el canvas (ancho x alto)
canvas = tk.Canvas(ventana, width=400, height=300, bg="white")
canvas.pack()

# Dibujar un rectángulo (x1, y1, x2, y2)
rect = canvas.create_rectangle(50, 50, 150, 100, fill="blue")

# Dibujar un círculo (óvalo con mismo ancho y alto)
circle = canvas.create_oval(200, 50, 250, 100, fill="red")

# Dibujar una línea
linea = canvas.create_line(0, 0, 400, 300, fill="green", width=2)

# Dibujar texto
texto = canvas.create_text(200, 150, text="¡Hola Canvas!", font=("Arial", 16), fill="purple")

ventana.mainloop()
