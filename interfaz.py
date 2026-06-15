import tkinter as tk
from tkinter import messagebox
from Game import Personaje
from PIL import Image, ImageTk
import random, time, math
from tkinter import scrolledtext

#***ADAPTAR TAMAÑO DE LAS IMAGENES***
def cargar_imagen_personaje(elemento):
    ruta = f"Personajes/{elemento.lower()}.png"
    imagen = Image.open(ruta).resize((180, 250))
    return ImageTk.PhotoImage(imagen)

def crear_personaje_rival():
    global personaje_rival
    personaje_rival = Personaje()
    personaje_rival.asignar_nombre()
    personaje_rival.asignar_elemento()
    personaje_rival.asignar_fuerza()
    personaje_rival.asignar_vitalidad()
    personaje_rival.asignar_defensa()
    personaje_rival.asignar_suerte()
    personaje_rival.asignar_dinero()
    return personaje_rival

def nuevo_personaje_rival():
    personaje_rival = Personaje()
    personaje_rival.asignar_nombre_auto()  # Usamos el método de la clase Personaje
    personaje_rival.asignar_elemento()
    personaje_rival.asignar_fuerza()
    personaje_rival.asignar_vitalidad()
    personaje_rival.asignar_defensa()
    personaje_rival.asignar_suerte()
    personaje_rival.asignar_dinero()
    return personaje_rival

class LoginVentana:
    def __init__(self, root):
        self.root = root
        self.root.title("Inicio de Juego")
        self.root.geometry("400x200+600+10")
        # Etiqueta
        self.label = tk.Label(root, text="Asigna un nombre a tu personaje:", font=("Arial", 12))
        self.label.place(x=50, y=40)
        # Entrada
        self.nombre_entry = tk.Entry(root, font=("Arial", 12), width=25)
        self.nombre_entry.place(x=50, y=80)
        # Botón
        self.boton_aceptar = tk.Button(root, text="Aceptar", font=("Arial", 12),command=self.abrir_ventana_principal)
        self.boton_aceptar.place(x=160, y=120)

    def abrir_ventana_principal(self):
        nombre = self.nombre_entry.get().strip()
        if not nombre:
            messagebox.showerror("Error", "Por favor, asigna un nombre a tu personaje.")
            return
        mi_personaje = Personaje() 
        mi_personaje.nombre = nombre

        if nombre.lower() == "shadow":
            mi_personaje.Shadow()
        else:
            mi_personaje.asignar_elemento()
            mi_personaje.asignar_fuerza()
            mi_personaje.asignar_vitalidad()
            mi_personaje.asignar_defensa()
            mi_personaje.asignar_suerte()
            mi_personaje.asignar_dinero()
            
        personaje_rival = nuevo_personaje_rival()      
            
        self.root.withdraw()
        ventana_principal = tk.Toplevel()
        
        app = VentanaPrincipal(ventana_principal, mi_personaje, personaje_rival)

class VentanaPrincipal:

    def __init__(self, ventana, personaje, personaje_rival):
        self.ventana = ventana
        self.personaje = personaje
        self.personaje_rival = personaje_rival
        self.ventana.title("Elementary Lucky")
        self.ventana.geometry("800x1000+600+10")
        self.ventana.resizable(False, False)
        self.ventana.overrideredirect(True)
        
        
        
        # Canvas igual al tamaño de la ventana
        self.canvas = tk.Canvas(ventana, width=800, height=1000, bg="white")
        self.canvas.pack()

        # Principales (escalado de y: 50→63, 450→563, 800→1000)
        rect1 = self.canvas.create_rectangle(0,   0, 800,  63, fill="#2c3e50")
        rect2 = self.canvas.create_rectangle(0,  63, 800, 563, fill="#1a5276")
        rect3 = self.canvas.create_rectangle(0, 563, 800,1000, fill="#7d6608")

        # Secundarios (tercios de ancho: 800/3≈266.7)
        rect2_1 = self.canvas.create_rectangle(0,    63, 266, 563, fill="#3498db")
        rect2_2 = self.canvas.create_rectangle(266,  63, 533, 563, fill="#27ae60")
        rect2_3 = self.canvas.create_rectangle(533,  63, 800, 563, fill="#e74c3c")

        # Terciarios (una franja adicional)
        rect3_1 = self.canvas.create_rectangle(0,  500, 800, 563, fill="#d4ac0d")
        rect3_2 = self.canvas.create_rectangle(0,  563, 800,1000, fill="#34495e")

        # Cuartos (pequeña barra dentro de la zona sec. superior)
        rect4_1 = self.canvas.create_rectangle(0,   63, 266, 100, fill="#1d6fa5")
        rect4_2 = self.canvas.create_rectangle(266, 63, 533, 100, fill="#219653")
        rect4_3 = self.canvas.create_rectangle(533, 63, 800, 100, fill="#c0392b")
        # Quintos rectandulo donse se mostraran las estadisticas de los pertsonajes
        rect_5_1 = self.canvas.create_rectangle(0,   350, 266, 500, fill="#aed6f1")
        rect_5_2 = self.canvas.create_rectangle(533,   350, 800, 500, fill="#f9e79f")

        # Sextos (tres rectangulos dentro de la zona ter. inferior)
        rect_6_1 = self.canvas.create_rectangle(266,  350, 533, 500, fill="#d4ac0d")

        

        # Etiquetas
        self.label = tk.Label(ventana, text="Elementary Lucky",font=("Arial", 16), bg="#2c3e50", fg="white")
        self.label.place(x=300, y=20)
        #Estadisticas
        self.label_nombre = tk.Label(ventana, text=personaje.nombre, font=("Arial", 14), bg="#1d6fa5", fg="white") 
        self.label_nombre.place(x=100, y=70)
        
        self.lbl_elemento = tk.Label(ventana, text=f"Elemento: {personaje.elemento}",font=("Arial", 12), bg="#aed6f1", fg="black")
        self.lbl_elemento.place(x=20, y=360)
        self.lbl_fuerza = tk.Label(ventana, text=f"Fuerza: {personaje.fuerza}",font=("Arial", 12), bg="#aed6f1", fg="black")
        self.lbl_fuerza.place(x=20, y=380)
        self.lbl_vitalidad = tk.Label(ventana, text=f"Vida: {personaje.vitalidad}",font=("Arial", 12), bg="#aed6f1", fg="black")
        self.lbl_vitalidad.place(x=20, y=400)
        self.lbl_defensa = tk.Label(ventana, text=f"Defensa: {personaje.defensa}", font=("Arial", 12), bg="#aed6f1", fg="black")
        self.lbl_defensa.place(x=20, y=420)
        self.lbl_suerte = tk.Label(ventana, text=f"Suerte: {personaje.suerte}", font=("Arial", 12), bg="#aed6f1", fg="black")
        self.lbl_suerte.place(x=20, y=440)
        self.lbl_dinero = tk.Label(ventana, text=f"Dinero: {personaje.dinero}", font=("Arial", 12), bg="#aed6f1", fg="black")
        self.lbl_dinero.place(x=20, y=460)
        
        self.label_nombre_rival = tk.Label(ventana, text=personaje_rival.nombre, font=("Arial", 14), bg="#a51d1d", fg="white") 
        self.label_nombre_rival.place(x=630, y=70)   
        self.lbl_elemento_rival = tk.Label(ventana, text=f"Elemento: {personaje_rival.elemento}",font=("Arial", 12), bg="#f9e79f", fg="black")
        self.lbl_elemento_rival.place(x=570, y=360)
        self.lbl_fuerza_rival = tk.Label(ventana, text=f"Fuerza: {personaje_rival.fuerza}",font=("Arial", 12), bg="#f9e79f", fg="black")
        self.lbl_fuerza_rival.place(x=570, y=380)
        self.lbl_vitalidad_rival = tk.Label(ventana, text=f"Vida: {personaje_rival.vitalidad}",font=("Arial", 12), bg="#f9e79f", fg="black")
        self.lbl_vitalidad_rival.place(x=570, y=400)
        self.lbl_defensa_rival = tk.Label(ventana, text=f"Defensa: {personaje_rival.defensa}", font=("Arial", 12), bg="#f9e79f", fg="black")
        self.lbl_defensa_rival.place(x=570, y=420)
        self.lbl_suerte_rival = tk.Label(ventana, text=f"Suerte: {personaje_rival.suerte}", font=("Arial", 12), bg="#f9e79f", fg="black")
        self.lbl_suerte_rival.place(x=570, y=440)
        self.lbl_dinero_rival = tk.Label(ventana, text=f"Dinero: {personaje_rival.dinero}", font=("Arial", 12), bg="#f9e79f", fg="black")
        self.lbl_dinero_rival.place(x=570, y=460)

        # Botones
        self.btn_opciones = tk.Button(ventana, text="Opciones",font=("Arial", 12), width=12, height=2,command=self.opciones)
        self.btn_opciones.place(x=0,   y=0)
        
        self.btn_salir = tk.Button(ventana, text="Salir",font=("Arial", 12), width=12, height=2,command=self.salir_juego)
        self.btn_salir.place(x=680, y=0)
        
        
        self.btn_tienda = tk.Button(ventana, text="Tienda", font=("Arial", 12),width=29, height=2, bg="#f99fea", command=self.Tienda)
        self.btn_tienda.place(x=0, y=505)
        self.btn_mapa = tk.Button(ventana, text="Mapa", font=("Arial", 12), width=29, height=2, bg="#a4f99f", command=self.Mapa)
        self.btn_mapa.place(x=266, y=505)
        self.btn_personajes = tk.Button(ventana, text="Personajes", font=("Arial", 12), width=29, height=2, bg="#9feaf9", command=self.Personajes)
        self.btn_personajes.place(x=533, y=505)
        
        #Botones de cuadro de peleas
        self.btn_iniciar_pelea = tk.Button(ventana, text="Iniciar Pelea", font=("Arial", 12), width=20, height=2, bg="#12f3e1", command=lambda: self.cuadro_pelea(personaje, personaje_rival))
        self.btn_iniciar_pelea.place(x=300, y=350)
        self.btn_detener_pelea = tk.Button(ventana, text="Detener Pelea", font=("Arial", 12), width=20, height=2, bg="#f312e1", command=self.detener_pelea)
        self.btn_detener_pelea.place(x=300, y=400)
        self.btn_revivir = tk.Button(ventana, text="Revivir", font=("Arial", 12), width=20, height=2, bg="#a1f312", command=self.revivir_personaje)
        self.btn_revivir.place(x=300, y=450)

        # Imagen del personaje (ajustada a escala)
        self.imagen_personaje = cargar_imagen_personaje(personaje.elemento)
        self.canvas.create_image(133, 225, image=self.imagen_personaje)
        self.imagen_personaje_rival = cargar_imagen_personaje(personaje_rival.elemento)
        self.canvas.create_image(665, 225, image=self.imagen_personaje_rival)
        
    def actualizar_estadisticas(self):
        # Actualizar estadísticas del personaje
        self.lbl_elemento.config(text=f"Elemento: {self.personaje.elemento}")
        self.lbl_fuerza.config(text=f"Fuerza: {self.personaje.fuerza}")
        self.lbl_vitalidad.config(text=f"Vida: {self.personaje.vitalidad}")
        self.lbl_defensa.config(text=f"Defensa: {self.personaje.defensa}")
        self.lbl_suerte.config(text=f"Suerte: {self.personaje.suerte}")
        self.lbl_dinero.config(text=f"Dinero: {self.personaje.dinero}")
        
        # Actualizar estadísticas del rival
        self.lbl_elemento_rival.config(text=f"Elemento: {self.personaje_rival.elemento}")
        self.lbl_fuerza_rival.config(text=f"Fuerza: {self.personaje_rival.fuerza}")
        self.lbl_vitalidad_rival.config(text=f"Vida: {self.personaje_rival.vitalidad}")
        self.lbl_defensa_rival.config(text=f"Defensa: {self.personaje_rival.defensa}")
        self.lbl_suerte_rival.config(text=f"Suerte: {self.personaje_rival.suerte}")
        self.lbl_dinero_rival.config(text=f"Dinero: {self.personaje_rival.dinero}")
        
    #FUNCIONES PRINCIPALES
    
    def salir_juego(self):
        self.ventana.destroy()

    def opciones(self):
        # Por ahora no hace nada
        pass
    def Tienda(self):
        if hasattr(self, 'ventana_mapa'):
            self.ventana_mapa.destroy()
        if hasattr(self, 'ventana_personajes'):
            self.ventana_personajes.destroy()
        self.ventana_tienda = tk.Toplevel()
        app = Tienda(self.ventana_tienda)
        
    def Mapa(self):
        if hasattr(self, 'ventana_tienda'):
            self.ventana_tienda.destroy()
        if hasattr(self, 'ventana_personajes'):
            self.ventana_personajes.destroy()     
        self.ventana_mapa = tk.Toplevel()
        app = Mapa(self.ventana_mapa)
        
    def Personajes(self):
        if hasattr(self, 'ventana_tienda'):
            self.ventana_tienda.destroy()
        if hasattr(self, 'ventana_mapa'):
            self.ventana_mapa.destroy() 
        self.ventana_personajes = tk.Toplevel()
        app = Personajes(self.ventana_personajes)
        
    def preparar_personaje(self):
        self.personaje.vida_constante = self.personaje.vitalidad
        self.personaje.fuerza_costante = self.personaje.fuerza
        self.personaje.defensa_costante = self.personaje.defensa

        
    def cuadro_pelea(self, personaje, personaje_rival):
        self.ventana_pelea = tk.Toplevel()
        self.pelea = CuadroPelea(self.ventana_pelea, personaje, personaje_rival, self)
        self.btn_iniciar_pelea.config(state=tk.DISABLED)
        self.btn_detener_pelea.config(state=tk.NORMAL)
        self.btn_continuar_pelea.config(state=tk.DISABLED)
        
    def detener_pelea(self):
        if hasattr(self, 'pelea'):
            self.peleta.detener_pelea()
            self.btn_iniciar_pelea.config(state=tk.NORMAL)
            self.btn_detener_pelea.config(state=tk.DISABLED)
            self.btn_continuar_pelea.config(state=tk.DISABLED)

    def revivir_personaje(self):       
            self.personaje.vitalidad = self.personaje.vida_constante
            self.btn_revivir.config(state=tk.DISABLED)
            self.actualizar_estadisticas()
            
    def finalizar_pelea(self):
        self.btn_revivir.config(state=tk.DISABLED)
        if hasattr(self, 'pelea'):
            self.pelea.escribir("\n=== Resultado de la batalla ===")
            if self.personaje.vitalidad <= 0 and self.personaje_rival.vitalidad <= 0:
                self.pelea.escribir("¡Es un empate!")
            elif self.personaje.vitalidad <= 0:
                self.pelea.escribir(f"¡{self.personaje_rival.nombre} gana la batalla!")
                self.pelea.escribir("Has perdido la batalla. Resusitar por 10 monedas?")
                if self.personaje.dinero >= 10:
                    self.personaje.dinero -= 10
                    self.btn_revivir.config(state=tk.NORMAL)
                    self.pelea.escribir(f"Has resucitado con {self.personaje.vitalidad} de vitalidad.")
                else:
                    self.pelea.escribir("No tienes suficiente dinero para resucitar.")                
                
            else:
                self.pelea.escribir(f"¡{self.personaje.nombre} gana la batalla!")
                self.pelea.escribir("¡Has ganado la batalla! +10 de dinero.")
                self.personaje.dinero += 10
            self.actualizar_estadisticas()

class Tienda:
    def __init__(self, ventana_tienda):
        self.ventana_tienda = ventana_tienda
        self.ventana_tienda.title("Tienda")
        self.ventana_tienda.geometry("800x415+600+595")
        self.ventana_tienda.resizable(False, False)
class Mapa:
    def __init__(self, ventana_mapa):
        self.ventana_mapa = ventana_mapa
        self.ventana_mapa.title("Mapa")
        self.ventana_mapa.geometry("800x415+600+595")
        self.ventana_mapa.resizable(False, False)
class Personajes:
    def __init__(self, ventana_personajes):
        self.ventana_personajes = ventana_personajes
        self.ventana_personajes.title("Personajes")
        self.ventana_personajes.geometry("800x415+600+595")
        self.ventana_personajes.resizable(False, False)
        
class CuadroPelea:
    def __init__(self, ventana_pelea, personaje, personaje_rival, ventana_principal):
        self.ventana_pelea = ventana_pelea
        self.ventana_pelea.geometry("266x250+867+110")
        self.ventana_pelea.resizable(False, False)
        self.ventana_pelea.overrideredirect(True)
        self.texto_pelea = scrolledtext.ScrolledText(self.ventana_pelea, wrap=tk.WORD, font=("Arial", 12))
        self.texto_pelea.pack(fill=tk.BOTH, expand=True)   
        
        self.preparar_personaje = ventana_principal.preparar_personaje
        self.preparar_personaje()
        self.personaje = personaje
        self.personaje_rival = personaje_rival
        self.ventana_principal = ventana_principal
        self.ronda = 1
        self.pelea_activa = True
        self.proxima_pelea = None

        self.ventana_pelea.after(1000, self.pelear)

    def escribir(self, mensaje):
        self.texto_pelea.insert(tk.END, mensaje + "\n")
        self.texto_pelea.see(tk.END)

    def detener_pelea(self):
        self.pelea_activa = False
        self.escribir("Pausa en la pelea")

    def continuar_pelea(self):
        if self.proxima_pelea:
            self.ventana_pelea.after(1000, self.proxima_pelea)
            self.pelea_activa = True
            self.proxima_pelea = None

    def pelear(self):
        if not self.pelea_activa:
            self.proxima_pelea = self.pelear
            return
        
        self.escribir(f"--- ¡Comienza la batalla! ---")
        self.escribir(f"{self.personaje.nombre} VS {self.personaje_rival.nombre}")

        if self.personaje.vitalidad <= 0 or self.personaje_rival.vitalidad <= 0:
            self.ventana_principal.finalizar_pelea()
            return
            

        ronda = self.ronda
        self.ronda += 1
        self.escribir(f"\n--- Ronda {self.ronda} ---")
        
        # Ataque del personaje
        ataque1 = random.randint(1, int(self.personaje.fuerza))
        ataque2 = random.randint(1, int(self.personaje_rival.fuerza))

        daño1 = max(1, ataque1 - self.personaje_rival.defensa)
        daño2 = max(1, ataque2 - self.personaje.defensa)
        daño1 = round(daño1, 0)
        daño2 = round(daño2, 0)
        
        # Función rompe escudo
        if ataque1 >= self.personaje.fuerza * 0.9:
            if self.personaje.elemento == "Aire":
                self.personaje_rival.defensa = max(self.personaje_rival.defensa - 5, 0)
                self.escribir(f" ¡{self.personaje.nombre} ejecuta Corta Escudo! Defensa de {self.personaje_rival.nombre} baja a {self.personaje_rival.defensa}")
            else:
                self.personaje_rival.defensa = max(self.personaje_rival.defensa - 2, 0)
                self.escribir(f" ¡{self.personaje.nombre} ejecuta Rompe Escudo! Defensa de {self.personaje_rival.nombre} baja a {self.personaje_rival.defensa}")
                
        if ataque2 >= self.personaje_rival.fuerza * 0.9:
            if self.personaje_rival.elemento == "Aire":
                self.personaje.defensa = max(self.personaje.defensa - 5, 0)
                self.escribir(f" ¡{self.personaje_rival.nombre} ejecuta Corta Escudo! Defensa de {self.personaje.nombre} baja a {self.personaje.defensa}")
            else:
                self.personaje.defensa = max(self.personaje.defensa - 2, 0)
                self.escribir(f" ¡{self.personaje_rival.nombre} ejecuta Rompe Escudo! Defensa de {self.personaje.nombre} baja a {self.personaje.defensa}")
        
        # Función esquiva del personaje 1 (si es Aire)
        if self.personaje.elemento == "Aire":
            esquivar1 = random.randint(1, 5)
            if esquivar1 == 3:
                self.escribir(f" {self.personaje.nombre} esquiva el ataque!")
            else:
                self.personaje.vitalidad -= daño2
        else:
            self.personaje.vitalidad -= daño2
            
        # Función esquiva del personaje 2 (si es Aire)
        if self.personaje_rival.elemento == "Aire":
            esquivar2 = random.randint(1, 5)
            if esquivar2 == 3:
                self.escribir(f" {self.personaje_rival.nombre} esquiva el ataque!")
            else:
                self.personaje_rival.vitalidad -= daño1
        else:
            self.personaje_rival.vitalidad -= daño1

        # Incrementar suerte
        self.personaje.suerte += random.randint(1, 5)
        self.personaje_rival.suerte += random.randint(1, 5)
        
        # ATAQUE ESPECIAL PERSONAJE 1
        daño_extra = 0
        if self.personaje.suerte >= 30:
            if self.personaje.elemento in ("Fuego", "Aire"):
                golpe_azar = random.randint(2, 6)
            else:
                golpe_azar = random.randint(1, 4)

            daño_extra = daño1 * golpe_azar
                
            # Pasiva del elemento tierra bloquea ataques especiales "Burst"
            if self.personaje_rival.elemento == "Tierra":
                daño_bloqueado = max(0, daño_extra - int(self.personaje_rival.defensa * 0.1))
                self.escribir(f" {self.personaje_rival.nombre} bloquea parte del ataque especial")
                self.escribir(f" {self.personaje.nombre} activa ataque especial: {daño_bloqueado} de daño extra.")
                self.personaje_rival.vitalidad -= daño_bloqueado
            else:
                self.escribir(f" {self.personaje.nombre} activa ataque especial: {daño_extra} de daño extra.")
                self.personaje_rival.vitalidad -= daño_extra
                
        # ATAQUE ESPECIAL PERSONAJE 2
        if self.personaje_rival.suerte >= 30:
            if self.personaje_rival.elemento in ("Fuego", "Aire"):
                golpe_azar = random.randint(2, 6)
            else:
                golpe_azar = random.randint(1, 4)

            daño_extra = daño2 * golpe_azar
                
            # Pasiva del elemento tierra bloquea ataques especiales "Burst"
            if self.personaje.elemento == "Tierra":
                daño_bloqueado = max(0, daño_extra - int(self.personaje.defensa * 0.1))
                self.escribir(f" {self.personaje.nombre} bloquea parte del ataque especial")
                self.escribir(f" {self.personaje_rival.nombre} activa ataque especial: {daño_bloqueado} de daño extra.")
                self.personaje.vitalidad -= daño_bloqueado
            else:
                self.escribir(f" {self.personaje_rival.nombre} activa ataque especial: {daño_extra} de daño extra.")
                self.personaje.vitalidad -= daño_extra

        # Reiniciar suerte
        self.personaje.suerte = 1
        self.personaje_rival.suerte = 1

        self.escribir(f"{self.personaje.nombre} hace {daño1} de daño.")
        self.escribir(f"{self.personaje_rival.nombre} hace {daño2} de daño.")
        self.escribir(f"{self.personaje.nombre} tiene {self.personaje.vitalidad} de vitalidad, Defensa: {self.personaje.defensa}")
        self.escribir(f"{self.personaje_rival.nombre} tiene {self.personaje_rival.vitalidad} de vitalidad, Defensa: {self.personaje_rival.defensa}")
        
        # Actualizar estadísticas en la ventana principal
        self.ventana_principal.actualizar_estadisticas()
        
        # Programar la siguiente ronda
        self.ventana_pelea.after(3000, self.pelear)

if __name__ == "__main__":
    #Descomenta la siguiente parte para trabajar con la ventana de login
    """
    root = tk.Tk()
    app_login = LoginVentana(root)
    root.mainloop()
    """
    ventana = tk.Tk()
    mi_personaje = Personaje()
    mi_personaje.nombre = "shadow"
    mi_personaje.Shadow()
    
    personaje_rival = nuevo_personaje_rival()

    app = VentanaPrincipal(ventana, mi_personaje, personaje_rival)
    ventana.mainloop()
    #"""