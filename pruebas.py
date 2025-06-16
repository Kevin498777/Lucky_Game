fuerza = 7
fuerza_final = 0
for _ in range(100):
    fuerza_final = fuerza * 0.1
    fuerza += fuerza_final
print(f" Fuerza exponencial {fuerza}")


fuerza_sumatoria = 7
fuerza_final_sumatoria = 1
for _ in range(100):
    fuerza_sumatoria += fuerza_sumatoria
print(f"Fuerza sumatoria {fuerza_sumatoria}")