import random
import time

class Personaje:
    def __init__(self):
        self.nombre = ""
        self.elemento = ""
        self.fuerza = 0
        self.vitalidad = 0
        self.defensa = 0
        self.suerte = 0
        self.dinero = 0
        self.vida_constante = 0
        self.defensa_costante = 0
#ASIGANR VALORES A LOS PERSONAJES#########
    def asignar_nombre(self):
        self.nombre = input("Asigna un nombre a tu personaje: ")

    def asignar_nombre_auto(self):
        nombre_aleatorio = ["Arkan", "Zephyr", "Nyra", "Thorne", "Eira", "Kael", "Liora", "Draven", "Selene", "Orin"]
        self.nombre = random.choice(nombre_aleatorio)

    def asignar_elemento(self): # Fucion para asignar el elemto aleatorio a dicho personaje
        elemento = random.randint(1, 4)
        if elemento == 1:
            self.elemento = "Fuego"
        elif elemento == 2:
            self.elemento = "Agua"
        elif elemento == 3:
            self.elemento = "Tierra"
        else:
            self.elemento = "Aire"
        
    def asignar_fuerza(self): # Funcion para asignar la fuerza segun su elemento
        if self.elemento == "Fuego":
            self.fuerza = random.randint(5, 15)
        elif self.elemento == "Agua":
            self.fuerza = random.randint(3, 12)
        elif self.elemento == "Tierra":
            self.fuerza = random.randint(2, 10)
        elif self.elemento == "Aire":
            self.fuerza = random.randint(1, 7)

    def asignar_vitalidad(self): # Funcion para asignar la vida segun su elemento
        if self.elemento == "Fuego":
            self.vitalidad = random.randint(30, 60)
        elif self.elemento == "Agua":
            self.vitalidad = random.randint(40, 90)
        elif self.elemento == "Tierra":
            self.vitalidad = random.randint(20, 40)
        elif self.elemento == "Aire":
            self.vitalidad = random.randint(10, 70)      
        self.vida_constante = self.vitalidad

    def asignar_defensa(self): # Funcion para asignar la defensa segun su elemento
        if self.elemento in ("Fuego", "Agua"):
            self.defensa = random.randint(1, 10)
        elif self.elemento == "Tierra":
            self.defensa = random.randint(5, 25)
        elif self.elemento == "Aire":
            self.defensa = random.randint(1, 6)           
        self.defensa_costante = self.defensa

    def asignar_suerte(self): # Funcion para asignar la suerte inicial esta es variable a lo largo de la partida
        self.suerte = random.randint(1, 20)

    def asignar_dinero(self): # Funcion para asignar dinero inicial
        self.dinero = 6

    def mostrar_personaje(self):
        print("\n=== Datos del personaje ===")
        print(f"Nombre: {self.nombre}")
        print(f"Elemento: {self.elemento}")
        print(f"Fuerza: {self.fuerza}")
        print(f"Vitalidad: {self.vitalidad:.1f} / {self.vida_constante:.1f}")
        print(f"Defensa: {self.defensa}")
        print(f"Suerte: {self.suerte}")
        print(f"Dinero: {self.dinero}")
        print("============================")


def tienda():
    def caso1():
        if mi_personaje.dinero >= 3:
            mi_personaje.vitalidad = mi_personaje.vida_constante
            mi_personaje.dinero -= 3
            print("🧪 Vida restaurada al máximo.")
        else:
            print(f"Dinero insuficiente {mi_personaje.dinero}")
        tienda()

    def caso2():
        if mi_personaje.dinero >= 3:
            mi_personaje.defensa = mi_personaje.defensa_costante
            mi_personaje.dinero -= 3
            print("🛡️ Defensa restaurada al máximo.")
        else:
            print(f"Dinero insuficiente {mi_personaje.dinero}")
        tienda()

    def caso3():
        if mi_personaje.dinero >= 7:
            mi_personaje.vida_constante += mi_personaje.vida_constante * 0.1
            mi_personaje.vitalidad = mi_personaje.vida_constante
            mi_personaje.dinero -= 7
            print("❤️ Vida aumentada en un 10%.")
        else:
            print(f"Dinero insuficiente {mi_personaje.dinero}")
        tienda()

    def caso4():
        Menu()

    print("\n===== Bienvenido a la tienda =====")
    print("[1] Vida al máximo     || Costo 3 monedas")
    print("[2] Defensa al máximo  || Costo 3 monedas")
    print("[3] Mejorar vida +10%  || Costo 7 monedas")
    print("[4] Volver al menú principal")
    print(f"Dinero: {mi_personaje.dinero}")

    opciones = {
        1: caso1,
        2: caso2,
        3: caso3,
        4: caso4
    }

    try:
        eleccion = int(input("Selecciona una opción (1-4): "))
        opciones.get(eleccion, lambda: print("Opción no válida"))()
    except ValueError:
        print("❌ Entrada inválida.")
        tienda()

def pelear(personaje1, personaje2):
    print("\n¡Comienza la batalla!")
    print(f"{personaje1.nombre} VS {personaje2.nombre}\n")
    time.sleep(2)
    ronda = 1

    while personaje1.vitalidad > 0 and personaje2.vitalidad > 0:
        print(f"\n--- Ronda {ronda} ---")
        ataque1 = random.randint(1, personaje1.fuerza)
        ataque2 = random.randint(1, personaje2.fuerza)

        daño1 = max(ataque1 - personaje2.defensa, 1)
        daño2 = max(ataque2 - personaje1.defensa, 1)

        if ataque1 == personaje1.fuerza:
            if personaje1.elemento == "Aire":
                personaje2.defensa = max(personaje2.defensa - 5, 0)
                print(f"🔥 ¡{personaje1.nombre} ejecuta Corta Escudo! Defensa de {personaje2.nombre} baja a {personaje2.defensa}")
                time.sleep(2)           
            else:
                personaje2.defensa = max(personaje2.defensa - 2, 0)
                print(f"🔥 ¡{personaje1.nombre} ejecuta Rompe Escudo! Defensa de {personaje2.nombre} baja a {personaje2.defensa}")
                time.sleep(2)
        if ataque2 == personaje2.fuerza:
            if personaje2.elemento == "Aire":
                personaje1.defensa = max(personaje1.defensa - 5, 0)
                print(f"🔥 ¡{personaje2.nombre} ejecuta Corta Escudo! Defensa de {personaje1.nombre} baja a {personaje1.defensa}")
                time.sleep(2)                
            else:   
                personaje1.defensa = max(personaje1.defensa - 2, 0)
                print(f"🔥 ¡{personaje2.nombre} ejecuta Rompe Escudo! Defensa de {personaje1.nombre} baja a {personaje1.defensa}")
                time.sleep(2)

        personaje1.vitalidad -= daño2
        personaje2.vitalidad -= daño1

        personaje1.suerte += random.randint(1, personaje1.suerte)
        personaje2.suerte += random.randint(1, personaje2.suerte)

        if personaje1.suerte >= 30:
            if personaje1.elemento in ("Fuego", "Aire"):
                golpe_azar = random.randint(2, 8)
                daño_extra = daño1 * golpe_azar
                personaje2.vitalidad -= daño_extra
                print(f"💥 {personaje1.nombre} activa ataque especial: {daño_extra} de daño extra.")
                personaje1.suerte = 1
                time.sleep(2)            
            else:    
                golpe_azar = random.randint(1, 5)
                daño_extra = daño1 * golpe_azar
                personaje2.vitalidad -= daño_extra
                print(f"💥 {personaje1.nombre} activa ataque especial: {daño_extra} de daño extra.")
                personaje1.suerte = 1
                time.sleep(2)
        if personaje2.suerte >= 30:
            if personaje2.elemento in ("Fuego", "Aire"):
                golpe_azar = random.randint(2, 8)
                daño_extra = daño2 * golpe_azar
                personaje1.vitalidad -= daño_extra
                print(f"💥 {personaje2.nombre} activa ataque especial: {daño_extra} de daño extra.")
                personaje2.suerte = 1
                time.sleep(2)                
            else:
                golpe_azar = random.randint(1, 5)
                daño_extra = daño2 * golpe_azar
                personaje1.vitalidad -= daño_extra
                print(f"💥 {personaje2.nombre} activa ataque especial: {daño_extra} de daño extra.")
                personaje2.suerte = 1
                time.sleep(2)

        print(f"{personaje1.nombre} hace {daño1} de daño.")
        print(f"{personaje2.nombre} hace {daño2} de daño.")
        print(f"{personaje1.nombre} tiene {personaje1.vitalidad} de vitalidad, Defensa: {personaje1.defensa}")
        print(f"{personaje2.nombre} tiene {personaje2.vitalidad} de vitalidad, Defensa: {personaje2.defensa}")
        time.sleep(3)
        ronda += 1

    print("\n=== Resultado de la batalla ===")
    if personaje1.vitalidad > personaje2.vitalidad:
        print(f"🏆 ¡{personaje1.nombre} gana la batalla!")
        mi_personaje.dinero += 5 # RESULTADO DE LA PELEA GANAS 5 MONEDAS
        print("Felicidades ganaste 5 monedas")
        evento = input("¿Buscar nueva batalla [1] o ir a la tienda [2]? ")
        if personaje_rival.vitalidad <= 0:
            nuevo_personaje_rival()
            personaje_rival.mostrar_personaje()
        if evento == "1":
            pelear(mi_personaje, personaje_rival)
        elif evento == "2":
            tienda()
        else:
            print("Opción inválida. Volviendo al menú principal.")
            Menu()
    elif personaje2.vitalidad > personaje1.vitalidad:
        print(f"🏆 ¡{personaje2.nombre} gana la batalla!")
        Menu()
    else:
        print("🤝 ¡Empate!")
        Menu()

def Menu():
    print("\n=== MENÚ PRINCIPAL ===")
    mi_personaje.mostrar_personaje()
    if personaje_rival.vitalidad <= 0:
        nuevo_personaje_rival()
        personaje_rival.mostrar_personaje()
    else:
        personaje_rival.mostrar_personaje()
    evento = input("\n[1] Iniciar pelea\n[2] Ir a la tienda\n[3] Versus\n[4] Salir\nSelecciona una opción: ")

    if evento == "1":
        if personaje_rival.vitalidad <= 0:
            nuevo_personaje_rival()
            pelear(mi_personaje, personaje_rival)
        else:
            pelear(mi_personaje, personaje_rival)
    elif evento == "2":
        tienda()
    elif evento == "3":
        crear_personaje()
        crear_personaje_rival()    
        Menu()
    elif evento == "4":
        print("👋 ¡Gracias por jugar!")
    else:
        print("Opción no válida.")
        Menu()

# === CREACIÓN DE PERSONAJES ===
def crear_personaje():
    global mi_personaje
    mi_personaje = Personaje()
    mi_personaje.asignar_nombre()
    mi_personaje.asignar_elemento()
    mi_personaje.asignar_fuerza()
    mi_personaje.asignar_vitalidad()
    mi_personaje.asignar_defensa()
    mi_personaje.asignar_suerte()
    mi_personaje.asignar_dinero()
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

def nuevo_personaje_rival():
    global personaje_rival
    personaje_rival = Personaje()
    personaje_rival.asignar_nombre_auto()
    personaje_rival.asignar_elemento()
    personaje_rival.asignar_fuerza()
    personaje_rival.asignar_vitalidad()
    personaje_rival.asignar_defensa()
    personaje_rival.asignar_suerte()
    personaje_rival.asignar_dinero()


# === INICIAR JUEGO ===
crear_personaje()
nuevo_personaje_rival()
Menu()

