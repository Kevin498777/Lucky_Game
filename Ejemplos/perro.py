# perro.py

class Perro:
    def __init__(self, nombre, raza, edad):
        self.nombre = nombre
        self.raza = raza
        self.edad = edad

    def ladrar(self):
        return f"{self.nombre} dice: ¡Guau guau!"

    def descripcion(self):
        return f"{self.nombre} es un {self.raza} de {self.edad} años."

    def cumplir_anios(self):
        self.edad += 1
        return f"{self.nombre} ha cumplido años y ahora tiene {self.edad} años."
