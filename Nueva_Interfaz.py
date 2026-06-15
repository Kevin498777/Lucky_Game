import tkinter as tk
from tkinter import ttk, messagebox, font
import random
import time
import math
from PIL import Image, ImageTk
import sys
import os

# ===========================================
# CLASE PERSONAJE (modificada para interfaz)
# ===========================================
class Personaje:
    def __init__(self):
        self.nombre = ""
        self.elemento = ""
        self.fuerza = 0
        self.vitalidad = 0
        self.defensa = 0
        self.suerte = 0
        self.dinero = 0
        self.fuerza_constante = self.fuerza
        self.vida_constante = self.vitalidad
        self.defensa_constante = self.defensa
        self.ultimo_danio = 0
        self.ultimo_ataque = ""
        
    # Personaje de testeo
    def Shadow(self):
        valor = 2
        self.elemento = "Shadow"
        self.fuerza = valor
        self.vitalidad = valor
        self.defensa = valor
        self.suerte = valor
        self.dinero = 12
        self.fuerza_constante = self.fuerza
        self.vida_constante = self.vitalidad
        self.defensa_constante = self.defensa
        
    def asignar_nombre(self, nombre=None):
        if nombre:
            self.nombre = nombre
            if self.nombre.lower() == "shadow":
                self.Shadow()
        else:
            return
        
    def asignar_nombre_auto(self):
        nombre_aleatorio = ["Arkan", "Zephyr", "Nyra", "Thorne", "Eira", "Kael", "Liora", "Draven", "Seleste", "Orion", "Colosus"]
        self.nombre = random.choice(nombre_aleatorio)
        
    def asignar_elemento(self, elemento=None):
        if elemento:
            self.elemento = elemento
        else:
            elemento_num = random.randint(1, 4)
            if elemento_num == 1:
                self.elemento = "Fuego"
            elif elemento_num == 2:
                self.elemento = "Agua"
            elif elemento_num == 3:
                self.elemento = "Tierra"
            else:
                self.elemento = "Aire"
                
    def asignar_fuerza(self, fuerza=None):
        if fuerza:
            self.fuerza = fuerza
        else:
            if self.elemento == "Fuego":
                self.fuerza = random.randint(5, 15)
            elif self.elemento == "Agua":
                self.fuerza = random.randint(3, 12)
            elif self.elemento == "Tierra":
                self.fuerza = random.randint(2, 10)
            elif self.elemento == "Aire":
                self.fuerza = random.randint(1, 7)
        self.fuerza_constante = self.fuerza
        
    def asignar_vitalidad(self, vitalidad=None):
        if vitalidad:
            self.vitalidad = vitalidad
        else:
            if self.elemento == "Fuego":
                self.vitalidad = random.randint(30, 60)
            elif self.elemento == "Agua":
                self.vitalidad = random.randint(40, 90)
            elif self.elemento == "Tierra":
                self.vitalidad = random.randint(20, 40)
            elif self.elemento == "Aire":
                self.vitalidad = random.randint(10, 70)
        self.vida_constante = self.vitalidad
        
    def asignar_defensa(self, defensa=None):
        if defensa:
            self.defensa = defensa
        else:
            if self.elemento in ("Fuego", "Agua"):
                self.defensa = random.randint(1, 10)
            elif self.elemento == "Tierra":
                self.defensa = random.randint(15, 25)
            elif self.elemento == "Aire":
                self.defensa = random.randint(1, 6)
        self.defensa_constante = self.defensa
        
    def asignar_suerte(self, suerte=None):
        if suerte:
            self.suerte = suerte
        else:
            self.suerte = random.randint(1, 20)
            
    def asignar_dinero(self, dinero=None):
        if dinero:
            self.dinero = dinero
        else:
            self.dinero = 6
            
    def recibir_danio(self, danio):
        self.vitalidad = max(0, self.vitalidad - danio)
        self.ultimo_danio = danio
        
    def reducir_defensa(self, cantidad):
        self.defensa = max(0, self.defensa - cantidad)
        
    def restaurar_vida(self):
        self.vitalidad = self.vida_constante
        
    def restaurar_defensa(self):
        self.defensa = self.defensa_constante
        
    def mejorar_vida(self):
        self.vida_constante += self.vida_constante * 0.1
        self.vitalidad = self.vida_constante
        
    def mejorar_defensa(self):
        self.defensa_constante += self.defensa_constante * 0.1
        self.defensa = self.defensa_constante
        
    def mejorar_fuerza(self):
        self.fuerza_constante += self.fuerza_constante * 0.1
        self.fuerza = self.fuerza_constante
        
    def esta_vivo(self):
        return self.vitalidad > 0

# ===========================================
# INTERFAZ GRÁFICA PRINCIPAL
# ===========================================
class JuegoRPG:
    def __init__(self, root):
        self.root = root
        self.root.title("Elemental Combat RPG")
        self.root.geometry("1200x800")
        self.root.configure(bg="#2c3e50")
        
        # Variables del juego
        self.mi_personaje = None
        self.personaje_rival = None
        self.en_combate = False
        self.ronda = 1
        self.log_mensajes = []
        
        # Colores y estilos
        self.colores = {
            "fondo": "#2c3e50",
            "panel": "#34495e",
            "texto": "#ecf0f1",
            "fuego": "#e74c3c",
            "agua": "#3498db",
            "tierra": "#d35400",
            "aire": "#1abc9c",
            "shadow": "#9b59b6",
            "boton": "#2980b9",
            "boton_hover": "#3498db",
            "vida": "#27ae60",
            "defensa": "#f39c12",
            "suerte": "#9b59b6"
        }
        
        # Fuentes
        self.fuente_titulo = font.Font(family="Arial", size=24, weight="bold")
        self.fuente_subtitulo = font.Font(family="Arial", size=16, weight="bold")
        self.fuente_normal = font.Font(family="Arial", size=12)
        self.fuente_pequena = font.Font(family="Arial", size=10)
        
        # Crear interfaz
        self.crear_interfaz()
        
    def crear_interfaz(self):
        # Frame principal
        self.frame_principal = tk.Frame(self.root, bg=self.colores["fondo"])
        self.frame_principal.pack(fill=tk.BOTH, expand=True)
        
        # Frame superior para título
        frame_titulo = tk.Frame(self.frame_principal, bg=self.colores["fondo"], height=80)
        frame_titulo.pack(fill=tk.X, pady=10)
        frame_titulo.pack_propagate(False)
        
        tk.Label(frame_titulo, text="⚔️ ELEMENTAL COMBAT RPG ⚔️", 
                font=self.fuente_titulo, bg=self.colores["fondo"], 
                fg=self.colores["texto"]).pack(expand=True)
        
        # Frame central
        frame_central = tk.Frame(self.frame_principal, bg=self.colores["fondo"])
        frame_central.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Panel jugador (izquierda)
        self.frame_jugador = tk.Frame(frame_central, bg=self.colores["panel"], 
                                      relief=tk.RAISED, borderwidth=3)
        self.frame_jugador.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(self.frame_jugador, text="TU PERSONAJE", font=self.fuente_subtitulo,
                bg=self.colores["panel"], fg=self.colores["texto"]).pack(pady=10)
        
        # Información del jugador
        self.info_jugador_frame = tk.Frame(self.frame_jugador, bg=self.colores["panel"])
        self.info_jugador_frame.pack(pady=10, padx=20)
        
        # Panel rival (derecha)
        self.frame_rival = tk.Frame(frame_central, bg=self.colores["panel"], 
                                    relief=tk.RAISED, borderwidth=3)
        self.frame_rival.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        tk.Label(self.frame_rival, text="RIVAL", font=self.fuente_subtitulo,
                bg=self.colores["panel"], fg=self.colores["texto"]).pack(pady=10)
        
        # Información del rival
        self.info_rival_frame = tk.Frame(self.frame_rival, bg=self.colores["panel"])
        self.info_rival_frame.pack(pady=10, padx=20)
        
        # Frame inferior para controles y registro de combate
        frame_inferior = tk.Frame(self.frame_principal, bg=self.colores["fondo"])
        frame_inferior.pack(fill=tk.BOTH, expand=False, pady=20, padx=20)
        
        # Frame para registro de combate
        frame_log = tk.Frame(frame_inferior, bg=self.colores["panel"], relief=tk.SUNKEN, borderwidth=2)
        frame_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(frame_log, text="REGISTRO DE COMBATE", font=self.fuente_subtitulo,
                bg=self.colores["panel"], fg=self.colores["texto"]).pack(pady=5)
        
        # Área de texto para el registro
        self.texto_log = tk.Text(frame_log, height=10, width=60, bg="#1a1a1a", 
                                 fg="white", font=("Consolas", 10), state=tk.DISABLED)
        scrollbar = tk.Scrollbar(frame_log, command=self.texto_log.yview)
        self.texto_log.configure(yscrollcommand=scrollbar.set)
        self.texto_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Frame para controles
        frame_controles = tk.Frame(frame_inferior, bg=self.colores["panel"], relief=tk.RAISED, borderwidth=2)
        frame_controles.pack(side=tk.RIGHT, fill=tk.BOTH, expand=False, padx=(10, 0))
        
        tk.Label(frame_controles, text="CONTROLES", font=self.fuente_subtitulo,
                bg=self.colores["panel"], fg=self.colores["texto"]).pack(pady=10)
        
        # Botones de control
        self.btn_crear_personaje = self.crear_boton(frame_controles, "🎭 Crear Personaje", 
                                                   self.crear_personaje_interfaz, 0)
        self.btn_combate = self.crear_boton(frame_controles, "⚔️ Iniciar Combate", 
                                           self.iniciar_combate, 1)
        self.btn_tienda = self.crear_boton(frame_controles, "🏪 Tienda", 
                                          self.abrir_tienda, 2)
        self.btn_atacar = self.crear_boton(frame_controles, "💥 Atacar", 
                                          self.ejecutar_ataque, 3)
        self.btn_especial = self.crear_boton(frame_controles, "✨ Ataque Especial", 
                                            self.ataque_especial, 4)
        self.btn_salir = self.crear_boton(frame_controles, "🚪 Salir", 
                                         self.root.quit, 5)
        
        # Inicialmente deshabilitar botones de combate
        self.btn_atacar.config(state=tk.DISABLED)
        self.btn_especial.config(state=tk.DISABLED)
        
        # Mostrar pantalla de inicio
        self.mostrar_pantalla_inicio()
    
    def crear_boton(self, parent, texto, comando, row):
        btn = tk.Button(parent, text=texto, font=self.fuente_normal, bg=self.colores["boton"],
                       fg="white", relief=tk.RAISED, borderwidth=2, command=comando,
                       cursor="hand2")
        btn.pack(pady=5, padx=20, fill=tk.X)
        
        # Efecto hover
        btn.bind("<Enter>", lambda e: btn.config(bg=self.colores["boton_hover"]))
        btn.bind("<Leave>", lambda e: btn.config(bg=self.colores["boton"]))
        
        return btn
    
    def mostrar_pantalla_inicio(self):
        self.agregar_log("✨ ¡Bienvenido a Elemental Combat RPG!")
        self.agregar_log("🎭 Crea tu personaje para comenzar")
        
    def crear_personaje_interfaz(self):
        # Ventana emergente para crear personaje
        ventana_crear = tk.Toplevel(self.root)
        ventana_crear.title("Crear Personaje")
        ventana_crear.geometry("500x600")
        ventana_crear.configure(bg=self.colores["fondo"])
        ventana_crear.transient(self.root)
        ventana_crear.grab_set()
        
        tk.Label(ventana_crear, text="CREAR PERSONAJE", font=self.fuente_titulo,
                bg=self.colores["fondo"], fg=self.colores["texto"]).pack(pady=20)
        
        # Nombre
        frame_nombre = tk.Frame(ventana_crear, bg=self.colores["fondo"])
        frame_nombre.pack(pady=10)
        tk.Label(frame_nombre, text="Nombre:", font=self.fuente_normal,
                bg=self.colores["fondo"], fg=self.colores["texto"]).pack(side=tk.LEFT)
        entry_nombre = tk.Entry(frame_nombre, font=self.fuente_normal, width=20)
        entry_nombre.pack(side=tk.LEFT, padx=10)
        entry_nombre.insert(0, "Heroe")
        
        # Elemento
        frame_elemento = tk.Frame(ventana_crear, bg=self.colores["fondo"])
        frame_elemento.pack(pady=15)
        tk.Label(frame_elemento, text="Elemento:", font=self.fuente_normal,
                bg=self.colores["fondo"], fg=self.colores["texto"]).pack()
        
        elemento_var = tk.StringVar(value="Fuego")
        elementos = ["Fuego", "Agua", "Tierra", "Aire"]
        
        for i, elem in enumerate(elementos):
            rb = tk.Radiobutton(frame_elemento, text=elem, variable=elemento_var, 
                               value=elem, font=self.fuente_normal,
                               bg=self.colores["fondo"], fg=self.colores["texto"],
                               selectcolor=self.colores["panel"])
            rb.pack()
        
        # Estadísticas base
        frame_stats = tk.Frame(ventana_crear, bg=self.colores["panel"], relief=tk.RAISED, borderwidth=2)
        frame_stats.pack(pady=20, padx=20, fill=tk.X)
        
        tk.Label(frame_stats, text="Estadísticas Base", font=self.fuente_subtitulo,
                bg=self.colores["panel"], fg=self.colores["texto"]).pack(pady=10)
        
        # Fuerza
        frame_fuerza = tk.Frame(frame_stats, bg=self.colores["panel"])
        frame_fuerza.pack(pady=5)
        tk.Label(frame_fuerza, text="Fuerza:", font=self.fuente_normal,
                bg=self.colores["panel"], fg=self.colores["texto"], width=10).pack(side=tk.LEFT)
        fuerza_var = tk.IntVar(value=10)
        escala_fuerza = tk.Scale(frame_fuerza, from_=1, to=20, variable=fuerza_var,
                                orient=tk.HORIZONTAL, length=200,
                                bg=self.colores["panel"], fg=self.colores["texto"])
        escala_fuerza.pack(side=tk.LEFT)
        
        # Vitalidad
        frame_vida = tk.Frame(frame_stats, bg=self.colores["panel"])
        frame_vida.pack(pady=5)
        tk.Label(frame_vida, text="Vitalidad:", font=self.fuente_normal,
                bg=self.colores["panel"], fg=self.colores["texto"], width=10).pack(side=tk.LEFT)
        vida_var = tk.IntVar(value=50)
        escala_vida = tk.Scale(frame_vida, from_=10, to=100, variable=vida_var,
                              orient=tk.HORIZONTAL, length=200,
                              bg=self.colores["panel"], fg=self.colores["texto"])
        escala_vida.pack(side=tk.LEFT)
        
        # Defensa
        frame_defensa = tk.Frame(frame_stats, bg=self.colores["panel"])
        frame_defensa.pack(pady=5)
        tk.Label(frame_defensa, text="Defensa:", font=self.fuente_normal,
                bg=self.colores["panel"], fg=self.colores["texto"], width=10).pack(side=tk.LEFT)
        defensa_var = tk.IntVar(value=5)
        escala_defensa = tk.Scale(frame_defensa, from_=1, to=20, variable=defensa_var,
                                 orient=tk.HORIZONTAL, length=200,
                                 bg=self.colores["panel"], fg=self.colores["texto"])
        escala_defensa.pack(side=tk.LEFT)
        
        def crear_y_cerrar():
            self.crear_personaje(
                entry_nombre.get(),
                elemento_var.get(),
                fuerza_var.get(),
                vida_var.get(),
                defensa_var.get()
            )
            ventana_crear.destroy()
        
        # Botones
        frame_botones = tk.Frame(ventana_crear, bg=self.colores["fondo"])
        frame_botones.pack(pady=20)
        
        tk.Button(frame_botones, text="Crear", font=self.fuente_normal,
                 bg=self.colores["boton"], fg="white", command=crear_y_cerrar).pack(side=tk.LEFT, padx=10)
        
        tk.Button(frame_botones, text="Aleatorio", font=self.fuente_normal,
                 bg=self.colores["boton"], fg="white", 
                 command=lambda: self.crear_personaje_aleatorio(ventana_crear)).pack(side=tk.LEFT, padx=10)
        
        tk.Button(frame_botones, text="Cancelar", font=self.fuente_normal,
                 bg="#e74c3c", fg="white", command=ventana_crear.destroy).pack(side=tk.LEFT, padx=10)
    
    def crear_personaje(self, nombre, elemento, fuerza, vida, defensa):
        self.mi_personaje = Personaje()
        self.mi_personaje.asignar_nombre(nombre)
        self.mi_personaje.asignar_elemento(elemento)
        self.mi_personaje.asignar_fuerza(fuerza)
        self.mi_personaje.asignar_vitalidad(vida)
        self.mi_personaje.asignar_defensa(defensa)
        self.mi_personaje.asignar_suerte(random.randint(1, 20))
        self.mi_personaje.asignar_dinero(6)
        
        # Crear rival automático
        self.crear_rival()
        
        # Actualizar interfaz
        self.actualizar_info_personajes()
        self.agregar_log(f"🎭 Personaje creado: {self.mi_personaje.nombre} ({self.mi_personaje.elemento})")
        self.agregar_log(f"💪 Fuerza: {self.mi_personaje.fuerza} | ❤️ Vida: {self.mi_personaje.vitalidad} | 🛡️ Defensa: {self.mi_personaje.defensa}")
        
        # Habilitar botones
        self.btn_combate.config(state=tk.NORMAL)
        self.btn_tienda.config(state=tk.NORMAL)
    
    def crear_personaje_aleatorio(self, ventana):
        ventana.destroy()
        self.mi_personaje = Personaje()
        self.mi_personaje.asignar_nombre_auto()
        self.mi_personaje.asignar_elemento()
        self.mi_personaje.asignar_fuerza()
        self.mi_personaje.asignar_vitalidad()
        self.mi_personaje.asignar_defensa()
        self.mi_personaje.asignar_suerte()
        self.mi_personaje.asignar_dinero()
        
        # Crear rival automático
        self.crear_rival()
        
        # Actualizar interfaz
        self.actualizar_info_personajes()
        self.agregar_log(f"🎭 Personaje creado aleatoriamente: {self.mi_personaje.nombre} ({self.mi_personaje.elemento})")
        self.agregar_log(f"💪 Fuerza: {self.mi_personaje.fuerza} | ❤️ Vida: {self.mi_personaje.vitalidad} | 🛡️ Defensa: {self.mi_personaje.defensa}")
        
        # Habilitar botones
        self.btn_combate.config(state=tk.NORMAL)
        self.btn_tienda.config(state=tk.NORMAL)
    
    def crear_rival(self):
        self.personaje_rival = Personaje()
        self.personaje_rival.asignar_nombre_auto()
        self.personaje_rival.asignar_elemento()
        self.personaje_rival.asignar_fuerza()
        self.personaje_rival.asignar_vitalidad()
        self.personaje_rival.asignar_defensa()
        self.personaje_rival.asignar_suerte()
        self.personaje_rival.asignar_dinero()
    
    def actualizar_info_personajes(self):
        # Limpiar frames de información
        for widget in self.info_jugador_frame.winfo_children():
            widget.destroy()
        
        for widget in self.info_rival_frame.winfo_children():
            widget.destroy()
        
        if self.mi_personaje:
            # Mostrar información del jugador
            color_elemento = self.obtener_color_elemento(self.mi_personaje.elemento)
            
            # Nombre y elemento
            tk.Label(self.info_jugador_frame, 
                    text=f"{self.mi_personaje.nombre}", 
                    font=("Arial", 18, "bold"),
                    bg=self.colores["panel"], fg=color_elemento).pack()
            
            tk.Label(self.info_jugador_frame, 
                    text=f"Elemento: {self.mi_personaje.elemento}", 
                    font=self.fuente_normal,
                    bg=self.colores["panel"], fg=self.colores["texto"]).pack(pady=5)
            
            # Barra de vida
            vida_porcentaje = (self.mi_personaje.vitalidad / self.mi_personaje.vida_constante) * 100
            frame_vida = tk.Frame(self.info_jugador_frame, bg=self.colores["panel"])
            frame_vida.pack(pady=5, fill=tk.X)
            
            tk.Label(frame_vida, text="❤️ Vida:", font=self.fuente_normal,
                    bg=self.colores["panel"], fg=self.colores["texto"], width=10).pack(side=tk.LEFT)
            
            # Barra de vida gráfica
            canvas_vida = tk.Canvas(frame_vida, height=20, width=200, bg="#333", highlightthickness=0)
            canvas_vida.pack(side=tk.LEFT)
            ancho_vida = (vida_porcentaje / 100) * 200
            canvas_vida.create_rectangle(0, 0, ancho_vida, 20, fill=self.colores["vida"], outline="")
            canvas_vida.create_text(100, 10, text=f"{self.mi_personaje.vitalidad:.1f}/{self.mi_personaje.vida_constante:.1f}", 
                                   fill="white", font=self.fuente_pequena)
            
            # Barra de defensa
            def_porcentaje = (self.mi_personaje.defensa / self.mi_personaje.defensa_constante) * 100 if self.mi_personaje.defensa_constante > 0 else 0
            frame_defensa = tk.Frame(self.info_jugador_frame, bg=self.colores["panel"])
            frame_defensa.pack(pady=5, fill=tk.X)
            
            tk.Label(frame_defensa, text="🛡️ Defensa:", font=self.fuente_normal,
                    bg=self.colores["panel"], fg=self.colores["texto"], width=10).pack(side=tk.LEFT)
            
            canvas_defensa = tk.Canvas(frame_defensa, height=20, width=200, bg="#333", highlightthickness=0)
            canvas_defensa.pack(side=tk.LEFT)
            ancho_def = (def_porcentaje / 100) * 200
            canvas_defensa.create_rectangle(0, 0, ancho_def, 20, fill=self.colores["defensa"], outline="")
            canvas_defensa.create_text(100, 10, text=f"{self.mi_personaje.defensa:.1f}/{self.mi_personaje.defensa_constante:.1f}", 
                                      fill="white", font=self.fuente_pequena)
            
            # Estadísticas
            stats_frame = tk.Frame(self.info_jugador_frame, bg=self.colores["panel"])
            stats_frame.pack(pady=10)
            
            # Fuerza
            tk.Label(stats_frame, text=f"💪 Fuerza: {self.mi_personaje.fuerza:.1f}", 
                    font=self.fuente_normal, bg=self.colores["panel"], fg=self.colores["texto"]).pack(anchor=tk.W)
            
            # Suerte
            tk.Label(stats_frame, text=f"🍀 Suerte: {self.mi_personaje.suerte}", 
                    font=self.fuente_normal, bg=self.colores["panel"], fg=self.colores["suerte"]).pack(anchor=tk.W)
            
            # Dinero
            tk.Label(stats_frame, text=f"💰 Dinero: {self.mi_personaje.dinero}", 
                    font=self.fuente_normal, bg=self.colores["panel"], fg="gold").pack(anchor=tk.W)
        
        if self.personaje_rival:
            # Mostrar información del rival
            color_elemento = self.obtener_color_elemento(self.personaje_rival.elemento)
            
            # Nombre y elemento
            tk.Label(self.info_rival_frame, 
                    text=f"{self.personaje_rival.nombre}", 
                    font=("Arial", 18, "bold"),
                    bg=self.colores["panel"], fg=color_elemento).pack()
            
            tk.Label(self.info_rival_frame, 
                    text=f"Elemento: {self.personaje_rival.elemento}", 
                    font=self.fuente_normal,
                    bg=self.colores["panel"], fg=self.colores["texto"]).pack(pady=5)
            
            # Barra de vida
            vida_porcentaje = (self.personaje_rival.vitalidad / self.personaje_rival.vida_constante) * 100
            frame_vida = tk.Frame(self.info_rival_frame, bg=self.colores["panel"])
            frame_vida.pack(pady=5, fill=tk.X)
            
            tk.Label(frame_vida, text="❤️ Vida:", font=self.fuente_normal,
                    bg=self.colores["panel"], fg=self.colores["texto"], width=10).pack(side=tk.LEFT)
            
            canvas_vida = tk.Canvas(frame_vida, height=20, width=200, bg="#333", highlightthickness=0)
            canvas_vida.pack(side=tk.LEFT)
            ancho_vida = (vida_porcentaje / 100) * 200
            canvas_vida.create_rectangle(0, 0, ancho_vida, 20, fill=self.colores["vida"], outline="")
            canvas_vida.create_text(100, 10, text=f"{self.personaje_rival.vitalidad:.1f}/{self.personaje_rival.vida_constante:.1f}", 
                                   fill="white", font=self.fuente_pequena)
            
            # Barra de defensa
            def_porcentaje = (self.personaje_rival.defensa / self.personaje_rival.defensa_constante) * 100 if self.personaje_rival.defensa_constante > 0 else 0
            frame_defensa = tk.Frame(self.info_rival_frame, bg=self.colores["panel"])
            frame_defensa.pack(pady=5, fill=tk.X)
            
            tk.Label(frame_defensa, text="🛡️ Defensa:", font=self.fuente_normal,
                    bg=self.colores["panel"], fg=self.colores["texto"], width=10).pack(side=tk.LEFT)
            
            canvas_defensa = tk.Canvas(frame_defensa, height=20, width=200, bg="#333", highlightthickness=0)
            canvas_defensa.pack(side=tk.LEFT)
            ancho_def = (def_porcentaje / 100) * 200
            canvas_defensa.create_rectangle(0, 0, ancho_def, 20, fill=self.colores["defensa"], outline="")
            canvas_defensa.create_text(100, 10, text=f"{self.personaje_rival.defensa:.1f}/{self.personaje_rival.defensa_constante:.1f}", 
                                      fill="white", font=self.fuente_pequena)
            
            # Estadísticas
            stats_frame = tk.Frame(self.info_rival_frame, bg=self.colores["panel"])
            stats_frame.pack(pady=10)
            
            # Fuerza
            tk.Label(stats_frame, text=f"💪 Fuerza: {self.personaje_rival.fuerza:.1f}", 
                    font=self.fuente_normal, bg=self.colores["panel"], fg=self.colores["texto"]).pack(anchor=tk.W)
            
            # Suerte
            tk.Label(stats_frame, text=f"🍀 Suerte: {self.personaje_rival.suerte}", 
                    font=self.fuente_normal, bg=self.colores["panel"], fg=self.colores["suerte"]).pack(anchor=tk.W)
    
    def obtener_color_elemento(self, elemento):
        if elemento == "Fuego":
            return self.colores["fuego"]
        elif elemento == "Agua":
            return self.colores["agua"]
        elif elemento == "Tierra":
            return self.colores["tierra"]
        elif elemento == "Aire":
            return self.colores["aire"]
        elif elemento == "Shadow":
            return self.colores["shadow"]
        else:
            return self.colores["texto"]
    
    def agregar_log(self, mensaje):
        self.log_mensajes.append(mensaje)
        
        # Actualizar el widget de texto
        self.texto_log.config(state=tk.NORMAL)
        self.texto_log.insert(tk.END, f"{mensaje}\n")
        self.texto_log.see(tk.END)
        self.texto_log.config(state=tk.DISABLED)
        
        # Limitar el número de mensajes
        if len(self.log_mensajes) > 50:
            self.log_mensajes.pop(0)
            self.texto_log.config(state=tk.NORMAL)
            self.texto_log.delete("1.0", "2.0")
            self.texto_log.config(state=tk.DISABLED)
    
    def iniciar_combate(self):
        if not self.mi_personaje or not self.personaje_rival:
            messagebox.showwarning("Advertencia", "Primero debes crear un personaje!")
            return
        
        self.en_combate = True
        self.ronda = 1
        
        # Habilitar botones de combate
        self.btn_atacar.config(state=tk.NORMAL)
        self.btn_especial.config(state=tk.NORMAL)
        self.btn_combate.config(state=tk.DISABLED)
        
        self.agregar_log("=" * 50)
        self.agregar_log(f"⚔️ ¡COMIENZA EL COMBATE! ⚔️")
        self.agregar_log(f"{self.mi_personaje.nombre} vs {self.personaje_rival.nombre}")
        self.agregar_log("=" * 50)
    
    def ejecutar_ataque(self):
        if not self.en_combate:
            return
        
        self.agregar_log(f"\n--- RONDA {self.ronda} ---")
        
        # Jugador ataca
        ataque_jugador = random.randint(1, int(self.mi_personaje.fuerza))
        danio_jugador = max(ataque_jugador - self.personaje_rival.defensa, 1)
        danio_jugador = round(danio_jugador, 1)
        
        # Verificar ataque rompe escudos
        if ataque_jugador >= self.mi_personaje.fuerza * 0.9:
            if self.mi_personaje.elemento == "Aire":
                reduccion = 5
            else:
                reduccion = 2
            self.personaje_rival.reducir_defensa(reduccion)
            self.agregar_log(f"🔥 ¡{self.mi_personaje.nombre} ejecuta Rompe Escudo! Defensa de {self.personaje_rival.nombre} baja {reduccion} puntos")
        
        # Rival ataca
        ataque_rival = random.randint(1, int(self.personaje_rival.fuerza))
        danio_rival = max(ataque_rival - self.mi_personaje.defensa, 1)
        danio_rival = round(danio_rival, 1)
        
        # Verificar ataque rompe escudos del rival
        if ataque_rival >= self.personaje_rival.fuerza * 0.9:
            if self.personaje_rival.elemento == "Aire":
                reduccion = 5
            else:
                reduccion = 2
            self.mi_personaje.reducir_defensa(reduccion)
            self.agregar_log(f"🔥 ¡{self.personaje_rival.nombre} ejecuta Rompe Escudo! Defensa de {self.mi_personaje.nombre} baja {reduccion} puntos")
        
        # Esquivar (solo para elemento Aire)
        esquiva_jugador = False
        if self.mi_personaje.elemento == "Aire":
            esquivar = random.randint(1, 5)
            if esquivar == 3:
                esquiva_jugador = True
                self.agregar_log(f"💨 {self.mi_personaje.nombre} esquiva el ataque!")
        
        esquiva_rival = False
        if self.personaje_rival.elemento == "Aire":
            esquivar = random.randint(1, 5)
            if esquivar == 3:
                esquiva_rival = True
                self.agregar_log(f"💨 {self.personaje_rival.nombre} esquiva el ataque!")
        
        # Aplicar daño
        if not esquiva_rival:
            self.personaje_rival.recibir_danio(danio_jugador)
            self.agregar_log(f"💥 {self.mi_personaje.nombre} ataca por {danio_jugador} de daño")
        
        if not esquiva_jugador:
            self.mi_personaje.recibir_danio(danio_rival)
            self.agregar_log(f"💥 {self.personaje_rival.nombre} ataca por {danio_rival} de daño")
        
        # Aumentar suerte
        self.mi_personaje.suerte += random.randint(1, 5)
        self.personaje_rival.suerte += random.randint(1, 5)
        
        # Actualizar interfaz
        self.actualizar_info_personajes()
        
        # Verificar si alguien murió
        if not self.mi_personaje.esta_vivo() or not self.personaje_rival.esta_vivo():
            self.finalizar_combate()
            return
        
        self.ronda += 1
    
    def ataque_especial(self):
        if not self.en_combate:
            return
        
        if self.mi_personaje.suerte < 30:
            self.agregar_log(f"❌ Suerte insuficiente para ataque especial (necesitas 30, tienes {self.mi_personaje.suerte})")
            return
        
        self.agregar_log(f"\n✨ {self.mi_personaje.nombre} ACTIVA ATAQUE ESPECIAL!")
        
        # Calcular daño base
        ataque_base = random.randint(1, int(self.mi_personaje.fuerza))
        danio_base = max(ataque_base - self.personaje_rival.defensa, 1)
        
        # Multiplicador según elemento
        if self.mi_personaje.elemento in ("Fuego", "Aire"):
            multiplicador = random.randint(2, 6)
        else:
            multiplicador = random.randint(1, 4)
        
        danio_especial = danio_base * multiplicador
        
        # Bloqueo del elemento Tierra
        if self.personaje_rival.elemento == "Tierra":
            danio_bloqueado = max(1, danio_especial - int(self.personaje_rival.defensa * 0.1))
            self.agregar_log(f"🛡️ {self.personaje_rival.nombre} bloquea parte del ataque especial")
            self.personaje_rival.recibir_danio(danio_bloqueado)
            self.agregar_log(f"💥 Ataque especial inflige {danio_bloqueado} de daño!")
        else:
            self.personaje_rival.recibir_danio(danio_especial)
            self.agregar_log(f"💥 Ataque especial inflige {danio_especial} de daño (x{multiplicador})!")
        
        # Resetear suerte
        self.mi_personaje.suerte = 1
        
        # El rival también ataca
        self.ejecutar_ataque_rival()
        
        # Actualizar interfaz
        self.actualizar_info_personajes()
        
        # Verificar si alguien murió
        if not self.mi_personaje.esta_vivo() or not self.personaje_rival.esta_vivo():
            self.finalizar_combate()
    
    def ejecutar_ataque_rival(self):
        # Ataque normal del rival
        ataque_rival = random.randint(1, int(self.personaje_rival.fuerza))
        danio_rival = max(ataque_rival - self.mi_personaje.defensa, 1)
        danio_rival = round(danio_rival, 1)
        
        # Esquivar
        esquiva = False
        if self.mi_personaje.elemento == "Aire":
            esquivar = random.randint(1, 5)
            if esquivar == 3:
                esquiva = True
                self.agregar_log(f"💨 {self.mi_personaje.nombre} esquiva el ataque!")
        
        if not esquiva:
            self.mi_personaje.recibir_danio(danio_rival)
            self.agregar_log(f"💥 {self.personaje_rival.nombre} contraataca por {danio_rival} de daño")
    
    def finalizar_combate(self):
        self.en_combate = False
        
        # Deshabilitar botones de combate
        self.btn_atacar.config(state=tk.DISABLED)
        self.btn_especial.config(state=tk.DISABLED)
        self.btn_combate.config(state=tk.NORMAL)
        
        # Determinar ganador
        if self.mi_personaje.esta_vivo() and not self.personaje_rival.esta_vivo():
            self.agregar_log("=" * 50)
            self.agregar_log(f"🏆 ¡{self.mi_personaje.nombre} GANA EL COMBATE! 🏆")
            self.mi_personaje.dinero += 10
            self.agregar_log(f"💰 Ganaste 10 monedas! Total: {self.mi_personaje.dinero}")
            self.agregar_log("=" * 50)
            
            # Crear nuevo rival
            self.crear_rival()
            self.actualizar_info_personajes()
            
        elif not self.mi_personaje.esta_vivo() and self.personaje_rival.esta_vivo():
            self.agregar_log("=" * 50)
            self.agregar_log(f"💀 ¡{self.personaje_rival.nombre} GANA EL COMBATE! 💀")
            self.agregar_log("=" * 50)
            
            # Preguntar si quiere revivir
            if self.mi_personaje.dinero >= 10:
                respuesta = messagebox.askyesno("Derrota", f"¿Quieres revivir por 10 monedas? (Tienes {self.mi_personaje.dinero})")
                if respuesta:
                    self.mi_personaje.dinero -= 10
                    self.mi_personaje.vitalidad = self.mi_personaje.vida_constante // 2
                    self.agregar_log(f"✨ Revivido con {self.mi_personaje.vitalidad} de vida")
                    self.actualizar_info_personajes()
                else:
                    self.agregar_log("👋 ¡Gracias por jugar!")
            else:
                messagebox.showinfo("Derrota", "Dinero insuficiente para revivir. ¡Mejor suerte la próxima vez!")
        
        else:
            self.agregar_log("=" * 50)
            self.agregar_log("🤝 ¡EMPATE! 🤝")
            self.agregar_log("=" * 50)
        
        self.actualizar_info_personajes()
    
    def abrir_tienda(self):
        if not self.mi_personaje:
            messagebox.showwarning("Advertencia", "Primero debes crear un personaje!")
            return
        
        # Ventana emergente para la tienda
        ventana_tienda = tk.Toplevel(self.root)
        ventana_tienda.title("Tienda Elemental")
        ventana_tienda.geometry("600x500")
        ventana_tienda.configure(bg=self.colores["fondo"])
        ventana_tienda.transient(self.root)
        ventana_tienda.grab_set()
        
        tk.Label(ventana_tienda, text="🏪 TIENDA ELEMENTAL", font=self.fuente_titulo,
                bg=self.colores["fondo"], fg="gold").pack(pady=20)
        
        # Información del dinero
        frame_dinero = tk.Frame(ventana_tienda, bg=self.colores["panel"], relief=tk.RAISED, borderwidth=2)
        frame_dinero.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Label(frame_dinero, text=f"💰 Dinero disponible: {self.mi_personaje.dinero}", 
                font=("Arial", 14, "bold"), bg=self.colores["panel"], fg="gold").pack(pady=10)
        
        # Productos de la tienda
        frame_productos = tk.Frame(ventana_tienda, bg=self.colores["fondo"])
        frame_productos.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        
        # Producto 1: Restaurar vida
        producto1 = tk.Frame(frame_productos, bg=self.colores["panel"], relief=tk.RAISED, borderwidth=1)
        producto1.pack(fill=tk.X, pady=5)
        
        tk.Label(producto1, text="🧪 Vida al máximo", font=self.fuente_normal,
                bg=self.colores["panel"], fg=self.colores["texto"]).pack(side=tk.LEFT, padx=10, pady=10)
        
        tk.Label(producto1, text="3 monedas", font=self.fuente_normal,
                bg=self.colores["panel"], fg="gold").pack(side=tk.RIGHT, padx=10)
        
        btn_comprar1 = tk.Button(producto1, text="Comprar", font=self.fuente_pequena,
                                bg=self.colores["boton"], fg="white",
                                command=lambda: self.comprar_restaurar_vida(ventana_tienda))
        btn_comprar1.pack(side=tk.RIGHT, padx=5)
        
        # Producto 2: Restaurar defensa
        producto2 = tk.Frame(frame_productos, bg=self.colores["panel"], relief=tk.RAISED, borderwidth=1)
        producto2.pack(fill=tk.X, pady=5)
        
        tk.Label(producto2, text="🛡️ Defensa al máximo", font=self.fuente_normal,
                bg=self.colores["panel"], fg=self.colores["texto"]).pack(side=tk.LEFT, padx=10, pady=10)
        
        tk.Label(producto2, text="3 monedas", font=self.fuente_normal,
                bg=self.colores["panel"], fg="gold").pack(side=tk.RIGHT, padx=10)
        
        btn_comprar2 = tk.Button(producto2, text="Comprar", font=self.fuente_pequena,
                                bg=self.colores["boton"], fg="white",
                                command=lambda: self.comprar_restaurar_defensa(ventana_tienda))
        btn_comprar2.pack(side=tk.RIGHT, padx=5)
        
        # Producto 3: Mejorar vida +10%
        producto3 = tk.Frame(frame_productos, bg=self.colores["panel"], relief=tk.RAISED, borderwidth=1)
        producto3.pack(fill=tk.X, pady=5)
        
        tk.Label(producto3, text="❤️🔼 Mejorar vida +10%", font=self.fuente_normal,
                bg=self.colores["panel"], fg=self.colores["texto"]).pack(side=tk.LEFT, padx=10, pady=10)
        
        tk.Label(producto3, text="7 monedas", font=self.fuente_normal,
                bg=self.colores["panel"], fg="gold").pack(side=tk.RIGHT, padx=10)
        
        btn_comprar3 = tk.Button(producto3, text="Comprar", font=self.fuente_pequena,
                                bg=self.colores["boton"], fg="white",
                                command=lambda: self.comprar_mejorar_vida(ventana_tienda))
        btn_comprar3.pack(side=tk.RIGHT, padx=5)
        
        # Producto 4: Mejorar defensa +10%
        producto4 = tk.Frame(frame_productos, bg=self.colores["panel"], relief=tk.RAISED, borderwidth=1)
        producto4.pack(fill=tk.X, pady=5)
        
        tk.Label(producto4, text="🛡️🔼 Mejorar defensa +10%", font=self.fuente_normal,
                bg=self.colores["panel"], fg=self.colores["texto"]).pack(side=tk.LEFT, padx=10, pady=10)
        
        tk.Label(producto4, text="7 monedas", font=self.fuente_normal,
                bg=self.colores["panel"], fg="gold").pack(side=tk.RIGHT, padx=10)
        
        btn_comprar4 = tk.Button(producto4, text="Comprar", font=self.fuente_pequena,
                                bg=self.colores["boton"], fg="white",
                                command=lambda: self.comprar_mejorar_defensa(ventana_tienda))
        btn_comprar4.pack(side=tk.RIGHT, padx=5)
        
        # Producto 5: Mejorar fuerza +10%
        producto5 = tk.Frame(frame_productos, bg=self.colores["panel"], relief=tk.RAISED, borderwidth=1)
        producto5.pack(fill=tk.X, pady=5)
        
        coste_fuerza = math.ceil(5 * (self.mi_personaje.fuerza / 10) ** 0.8)
        
        tk.Label(producto5, text="💪🔼 Mejorar fuerza +10%", font=self.fuente_normal,
                bg=self.colores["panel"], fg=self.colores["texto"]).pack(side=tk.LEFT, padx=10, pady=10)
        
        tk.Label(producto5, text=f"{coste_fuerza} monedas", font=self.fuente_normal,
                bg=self.colores["panel"], fg="gold").pack(side=tk.RIGHT, padx=10)
        
        btn_comprar5 = tk.Button(producto5, text="Comprar", font=self.fuente_pequena,
                                bg=self.colores["boton"], fg="white",
                                command=lambda: self.comprar_mejorar_fuerza(ventana_tienda, coste_fuerza))
        btn_comprar5.pack(side=tk.RIGHT, padx=5)
        
        # Botón cerrar
        tk.Button(ventana_tienda, text="Cerrar Tienda", font=self.fuente_normal,
                 bg="#e74c3c", fg="white", command=ventana_tienda.destroy).pack(pady=20)
    
    def comprar_restaurar_vida(self, ventana):
        if self.mi_personaje.dinero >= 3:
            self.mi_personaje.dinero -= 3
            self.mi_personaje.restaurar_vida()
            self.agregar_log("🧪 Vida restaurada al máximo")
            self.actualizar_info_personajes()
            ventana.destroy()
            self.abrir_tienda()
        else:
            messagebox.showwarning("Dinero insuficiente", f"Necesitas 3 monedas, tienes {self.mi_personaje.dinero}")
    
    def comprar_restaurar_defensa(self, ventana):
        if self.mi_personaje.dinero >= 3:
            self.mi_personaje.dinero -= 3
            self.mi_personaje.restaurar_defensa()
            self.agregar_log("🛡️ Defensa restaurada al máximo")
            self.actualizar_info_personajes()
            ventana.destroy()
            self.abrir_tienda()
        else:
            messagebox.showwarning("Dinero insuficiente", f"Necesitas 3 monedas, tienes {self.mi_personaje.dinero}")
    
    def comprar_mejorar_vida(self, ventana):
        if self.mi_personaje.dinero >= 7:
            self.mi_personaje.dinero -= 7
            self.mi_personaje.mejorar_vida()
            self.agregar_log("❤️🔼 Vida aumentada en un 10%")
            self.actualizar_info_personajes()
            ventana.destroy()
            self.abrir_tienda()
        else:
            messagebox.showwarning("Dinero insuficiente", f"Necesitas 7 monedas, tienes {self.mi_personaje.dinero}")
    
    def comprar_mejorar_defensa(self, ventana):
        if self.mi_personaje.dinero >= 7:
            self.mi_personaje.dinero -= 7
            self.mi_personaje.mejorar_defensa()
            self.agregar_log("🛡️🔼 Defensa aumentada en un 10%")
            self.actualizar_info_personajes()
            ventana.destroy()
            self.abrir_tienda()
        else:
            messagebox.showwarning("Dinero insuficiente", f"Necesitas 7 monedas, tienes {self.mi_personaje.dinero}")
    
    def comprar_mejorar_fuerza(self, ventana, coste):
        if self.mi_personaje.dinero >= coste:
            self.mi_personaje.dinero -= coste
            self.mi_personaje.mejorar_fuerza()
            self.agregar_log(f"💪🔼 Fuerza aumentada en un 10%. Ahora {self.mi_personaje.fuerza:.1f}")
            self.actualizar_info_personajes()
            ventana.destroy()
            self.abrir_tienda()
        else:
            messagebox.showwarning("Dinero insuficiente", f"Necesitas {coste} monedas, tienes {self.mi_personaje.dinero}")

# ===========================================
# EJECUTAR LA APLICACIÓN
# ===========================================
if __name__ == "__main__":
    root = tk.Tk()
    app = JuegoRPG(root)
    root.mainloop()