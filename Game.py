import random
import time
import math


    


class Personaje:
    def __init__(self):
        self.nombre = ""
        self.elemento = ""
        self.fuerza = 0
        self.vitalidad = 0
        self.defensa = 0
        self.suerte = 0
        self.dinero = 0
        self.fuerza_costante = self.fuerza
        self.vida_constante = self.vitalidad
        self.defensa_costante = self.defensa
    #Personaje de testeo    
    def Shadow(self):
        valor = 2
        self.elemento = "Shadow"
        self.fuerza = valor
        self.vitalidad = valor
        self.defensa = valor
        self.suerte = valor
        self.dinero = 12
        self.fuerza_costante = self.fuerza
        self.vida_constante = self.vitalidad
        self.defensa_costante = self.defensa
        
#ASIGANR VALORES A LOS PERSONAJES#########
    def asignar_nombre(self):
        self.nombre = input("Asigna un nombre a tu personaje: ")
        if self.nombre.lower() == "shadow":
            self.Shadow()

    def asignar_nombre_auto(self):
        nombre_aleatorio = ["Arkan", "Zephyr", "Nyra", "Thorne", "Eira", "Kael", "Liora", "Draven", "Seleste", "Orion", "Colosus"]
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
        self.fuerza_costante = self.fuerza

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
            self.defensa = random.randint(15, 25)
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
        print(f"Vitalidad: {round(self.vitalidad, 1)} / {round(self.vida_constante, 1)}")
        print(f"Defensa: {self.defensa}")
        print(f"Suerte: {self.suerte}")
        print(f"Dinero: {self.dinero}")
        print("============================")

#Tienda *************************************************************
# Parámetros de ajuste
precio_base = 5
alpha = 0.8


def coste_mejora(fuerza_actual):
    return math.ceil(precio_base * (fuerza_actual / 10) ** alpha)

def tienda():
    while True:
        coste_f = coste_mejora(mi_personaje.fuerza)
        
        print("\n===== Bienvenido a la tienda =====")
        print("[1] Vida al máximo        || Costo 3 monedas")
        print("[2] Defensa al máximo     || Costo 3 monedas")
        print("[3] Mejorar vida +10%     || Costo 7 monedas")
        print("[4] Mejorar defensa +10%  || Costo 7 monedas")
        print(f"[5] Mejorar fuerza +10%   || Costo {coste_f} monedas")
        print("[0] Volver al menú principal")
        print(f"Dinero: {mi_personaje.dinero}")

        try:
            caso = int(input("Selecciona una opción (0-4): "))
        except ValueError:
            print("❌ Entrada inválida.")
            continue

        if caso == 0:
            Menu()
            break

        elif caso == 1: # Funcion para rellenar la vida al maximo
            if mi_personaje.dinero >= 3:
                mi_personaje.dinero -= 3
                mi_personaje.vitalidad = mi_personaje.vida_constante
                print("🧪 Vida restaurada al máximo.")
            else:
                print(f"Dinero insuficiente {mi_personaje.dinero}")

        elif caso == 2: # Fucion para rellenar el escudo al maximo
            if mi_personaje.dinero >= 3:
                mi_personaje.dinero -= 3
                mi_personaje.defensa = mi_personaje.defensa_costante
                print("🛡️ Defensa restaurada al máximo.")
            else:
                print(f"Dinero insuficiente {mi_personaje.dinero}")

        elif caso == 3: # Funcion para mejorar la vida maxima
            if mi_personaje.vitalidad == mi_personaje.vida_constante:
                if mi_personaje.dinero >= 7:
                    mi_personaje.dinero -= 7
                    mi_personaje.vida_constante += mi_personaje.vida_constante * 0.1
                    mi_personaje.vitalidad = mi_personaje.vida_constante
                    print("❤️🔼 Vida aumentada en un 10%.")
                else:
                    print(f"Dinero insuficiente {mi_personaje.dinero}")
            else:
                print("Restaura la vida maxima para aplicar la mejora")

        elif caso == 4: # Funcion para mejorar la defensa maxima
            if mi_personaje.defensa == mi_personaje.defensa_costante:
                if mi_personaje.dinero >= 7:
                    mi_personaje.dinero -= 7
                    mi_personaje.defensa_costante += mi_personaje.defensa_costante * 0.1
                    mi_personaje.defensa = mi_personaje.defensa_costante
                    print("🛡️🔼 Defensa aumentada en un 10%.")
                else:
                    print(f"Dinero insuficiente {mi_personaje.dinero}")
            else:
                print("Restaura la defensa maxima para aplicar la mejora")
        elif caso == 5:
            if mi_personaje.dinero >= coste_f:
                mi_personaje.dinero -= coste_f
                mi_personaje.fuerza_costante += mi_personaje.fuerza_costante * 0.1
                mi_personaje.fuerza = mi_personaje.fuerza_costante
                print(f"💪🔼 Fuerza aumentada en un 10%. Ahora {mi_personaje.fuerza:.1f}.")
            else:
                print(f"Dinero insuficiente ({mi_personaje.dinero} < {coste_f})")
        else:
            print("❌ Opción no válida.")
#*************************************************************************************
def pelear(personaje1, personaje2):
    print("\n¡Comienza la batalla!")
    print(f"{personaje1.nombre} VS {personaje2.nombre}\n")
    time.sleep(2)
    ronda = 1

    while personaje1.vitalidad > 0 and personaje2.vitalidad > 0:
        print(f"\n--- Ronda {ronda} ---")
        ataque1 = random.randint(1, int(personaje1.fuerza))
        ataque2 = random.randint(1, int(personaje2.fuerza))

        daño1 = max(ataque1 - personaje2.defensa, 1)
        daño2 = max(ataque2 - personaje1.defensa, 1)
        daño1 = round(daño1, 1)
        daño2 = round(daño2, 1)

        # FUNCION ROMPE ESCUDO************************
        if ataque1 >= personaje1.fuerza * 0.9:
            if personaje1.elemento == "Aire":
                personaje2.defensa = max(personaje2.defensa - 5, 0)
                print(f"🔥 ¡{personaje1.nombre} ejecuta Corta Escudo! Defensa de {personaje2.nombre} baja a {personaje2.defensa}")
            else:
                personaje2.defensa = max(personaje2.defensa - 2, 0)
                print(f"🔥 ¡{personaje1.nombre} ejecuta Rompe Escudo! Defensa de {personaje2.nombre} baja a {personaje2.defensa}")
            #time.sleep(2)           
        if ataque2 >= personaje2.fuerza * 0.9:
            if personaje2.elemento == "Aire":
                personaje1.defensa = max(personaje1.defensa - 5, 0)
                print(f"🔥 ¡{personaje2.nombre} ejecuta Corta Escudo! Defensa de {personaje1.nombre} baja a {personaje1.defensa}")
                #time.sleep(2)                
            else:   
                personaje1.defensa = max(personaje1.defensa - 2, 0)
                print(f"🔥 ¡{personaje2.nombre} ejecuta Rompe Escudo! Defensa de {personaje1.nombre} baja a {personaje1.defensa}")
                #time.sleep(2)
        #****************************
        # Esquiva del personaje 1 (si es Aire)
        if personaje1.elemento == "Aire":
            esquivar1 = random.randint(1, 5)
            if esquivar1 == 3:
                print(f"💨 {personaje1.nombre} esquiva el ataque!")
            else:
                personaje1.vitalidad -= daño2
        else:
            personaje1.vitalidad -= daño2

        # Esquiva del personaje 2 (si es Aire)
        if personaje2.elemento == "Aire":
            esquivar2 = random.randint(1, 5)
            if esquivar2 == 3:
                print(f"💨 {personaje2.nombre} esquiva el ataque!")
            else:
                personaje2.vitalidad -= daño1
        else:
            personaje2.vitalidad -= daño1

        
        personaje1.suerte += random.randint(1, 5)
        personaje2.suerte += random.randint(1, 5)

#ATAQUE ESPECIAL
        if personaje1.suerte >= 30:
            if personaje1.elemento in ("Fuego", "Aire"):
                golpe_azar = random.randint(2, 6)
            else:
                golpe_azar = random.randint(1, 4)

            daño_extra = daño1 * golpe_azar
# Pasiva del elemento tierra bloquea ataques especiales "Burst"
            if personaje2.elemento == "Tierra":
                daño_bloqueado = max(0, daño_extra - int(personaje2.defensa * 0.1))
                print(f"🛡️ {personaje2.nombre} bloquea parte del ataque especial")
                print(f"💥 {personaje1.nombre} activa ataque especial: {daño_bloqueado} de daño extra.")
                personaje2.vitalidad -= daño_bloqueado
            else:
                print(f"💥 {personaje1.nombre} activa ataque especial: {daño_extra} de daño extra.")
                personaje2.vitalidad -= daño_extra

            personaje1.suerte = 1
            #time.sleep(2)
            #*****************************
            # ATAQUE ESPECIAL PERSONAJE 2
        if personaje2.suerte >= 30:
            if personaje2.elemento in ("Fuego", "Aire"):
                golpe_azar = random.randint(2, 6)
            else:
                golpe_azar = random.randint(1, 4)

            daño_extra = daño2 * golpe_azar
# Pasiva del elemento tierra bloquea ataques especiales "Burst"
            if personaje1.elemento == "Tierra":
                daño_bloqueado = max(1, daño_extra - int(personaje1.defensa * 0.1))
                print(f"🛡️ {personaje1.nombre} bloquea parte del ataque especial")
                print(f"💥 {personaje2.nombre} activa ataque especial: {daño_bloqueado} de daño extra.")
                personaje1.vitalidad -= daño_bloqueado
            else:
                print(f"💥 {personaje2.nombre} activa ataque especial: {daño_extra} de daño extra.")
                personaje1.vitalidad -= daño_extra

            personaje2.suerte = 1
            #time.sleep(2)

        print(f"{personaje1.nombre} hace {daño1} de daño.")
        print(f"{personaje2.nombre} hace {daño2} de daño.")
        print(f"{personaje1.nombre} tiene {personaje1.vitalidad} de vitalidad, Defensa: {personaje1.defensa}")
        print(f"{personaje2.nombre} tiene {personaje2.vitalidad} de vitalidad, Defensa: {personaje2.defensa}")
        #time.sleep(3)
        ronda += 1

    print("\n=== Resultado de la batalla ===")
    if personaje1.vitalidad > personaje2.vitalidad:
        mi_personaje.mostrar_personaje()
        print(f"🏆 ¡{personaje1.nombre} gana la batalla!")
        mi_personaje.dinero += 10 # RESULTADO DE LA PELEA GANAS 5 MONEDAS
        print("Felicidades ganaste 10 monedas")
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
        eventor = input(f"Resusitar por 10 monedas? |${mi_personaje.dinero}| preciona 1 para resusitar: ")
        if personaje1.dinero >= 10:
            personaje1.dinero -= 10
            if eventor == "1":
                media_vida = mi_personaje.vida_constante // 2
                mi_personaje.vitalidad = media_vida
                Menu()
        else:
            print("\nDinero insuficiente")
            print("👋 ¡Gracias por jugar!")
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
    if mi_personaje.nombre == "shadow":
        return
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

#crear_personaje()
#nuevo_personaje_rival()
#Menu()




