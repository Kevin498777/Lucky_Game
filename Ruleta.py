import random

class Jugador():
    def __init__(self, nombre, dinero):
        self.nombre = nombre
        self.dinero = dinero

class Ruleta():
    def __init__(self, jugador):
        self.jugador = jugador
    def cuadro_1(self):
        lista_numeros = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        pesos = [1 if n != 7 else 0.1 for n in lista_numeros]
        primer_numero = random.choices(lista_numeros, weights=pesos)[0]
        return primer_numero
    def cuadro_2(self):
        lista_numeros = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        pesos = [1 if n != 7 else 0.1 for n in lista_numeros]
        segundo_numero = random.choices(lista_numeros, weights=pesos)[0]
        return segundo_numero
    def cuadro_3(self):
        lista_numeros = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        pesos = [1 if n != 7 else 0.1 for n in lista_numeros]
        tercer_numero = random.choices(lista_numeros, weights=pesos)[0]
        return tercer_numero

class Apuesta():
    def __init__(self, jugador, tipo_apuesta, monto):
        self.jugador = jugador
        self.tipo_apuesta = tipo_apuesta
        self.monto = monto
    def realizar_apuesta(self, ruleta):
        if self.monto > self.jugador.dinero:
            return "No tienes suficiente dinero para hacer esta apuesta."
        self.jugador.dinero -= self.monto
        numero1 = ruleta.cuadro_1()
        numero2 = ruleta.cuadro_2()
        numero3 = ruleta.cuadro_3()
        resultados = (numero1, numero2, numero3)
        if self.tipo_apuesta == "triple":
            if numero1 == numero2 == numero3:
                ganancia = self.monto * 5
                self.jugador.dinero += ganancia
                return f"¡Felicidades {self.jugador.nombre}! Ganaste {ganancia}. Resultados: {resultados}"
            else:
                return f"Lo siento {self.jugador.nombre}, perdiste tu apuesta de {self.monto}. Resultados: {resultados}"
        elif self.tipo_apuesta == "doble":
            if numero1 == numero2 or numero2 == numero3 or numero1 == numero3:
                ganancia = self.monto * 3
                self.jugador.dinero += ganancia
                return f"¡Felicidades {self.jugador.nombre}! Ganaste {ganancia}. Resultados: {resultados}"
            else:
                return f"Lo siento {self.jugador.nombre}, perdiste tu apuesta de {self.monto}. Resultados: {resultados}"
        elif self.tipo_apuesta == "simple":
            if numero1 == 7 or numero2 == 7 or numero3 == 7:
                ganancia = self.monto * 2
                self.jugador.dinero += ganancia
                return f"¡Felicidades {self.jugador.nombre}! Ganaste {ganancia}. Resultados: {resultados}"
            else:
                return f"Lo siento {self.jugador.nombre}, perdiste tu apuesta de {self.monto}. Resultados: {resultados}"
        else:
            return "Tipo de apuesta no válido. Usa 'triple', 'doble' o 'simple'."
# Ejemplo de uso
if __name__ == "__main__":
    jugador1 = Jugador("Alice", 100)
    ruleta = Ruleta(jugador1)
    apuesta1 = Apuesta(jugador1, "triple", 10)
    print(apuesta1.realizar_apuesta(ruleta))
    print(f"Dinero restante de {jugador1.nombre}: {jugador1.dinero}")
    apuesta2 = Apuesta(jugador1, "doble", 20)
    print(apuesta2.realizar_apuesta(ruleta))
    print(f"Dinero restante de {jugador1.nombre}: {jugador1.dinero}")
    apuesta3 = Apuesta(jugador1, "simple", 15)
    print(apuesta3.realizar_apuesta(ruleta))
    print(f"Dinero restante de {jugador1.nombre}: {jugador1.dinero}")