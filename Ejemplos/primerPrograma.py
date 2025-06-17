numeros  = list(map(int, input().split(",")))
pares = 0
inpares = 0
num_sin_duplicados = []
num_primos = []

for i in numeros:
    if i not in num_sin_duplicados:
        num_sin_duplicados.append(i)
            
                   
           

for i in num_sin_duplicados:
    if i % 2 == 0:
        pares += 1
    else:
        inpares += 1
 
#No supe como sacar los numeros primos
    

print(f"Lista sin duplicados y ordenada:{num_sin_duplicados}")        
print(f"Números pares:{pares}")
print(f"Números impares:{inpares}")
print(f"Números primos:{num_primos}")