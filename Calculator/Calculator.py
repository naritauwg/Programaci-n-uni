def sumar(a, b):
    return a + b

def restar(a, b):
    return a - b

def multiplicar(a, b):
    return a * b

def dividir(a, b):
    if b == 0:
        return "¡Error! No se puede dividir entre cero."
    return a / b

def calculadora():
    print("====================================")
    print("   ¡LA MASTER CALCULADORA!    ")
    print("====================================")
    
    while True:
        print("\n¿Qué vamos a hacer hoy?")
        print("1. Sumar")
        print("2. Restar")
        print("3. Multiplicar")
        print("4. Dividir")
        print("5. Salir")
        
        opcion = input("\nMarca tu opción (1-5): ")
        
        if opcion == '5':
            print("\n¡Hablamos luego, pana! Cuídate.")
            break
            
        if opcion in ['1', '2', '3', '4']:
            try:
                num1 = float(input("Mete el primer número: "))
                num2 = float(input("Mete el segundo número: "))
            except ValueError:
                print("Pon números válidos, no letras.")
                continue
            
            if opcion == '1':
                print(f"\n-> Resultado: {num1} + {num2} = {sumar(num1, num2)}")
            elif opcion == '2':
                print(f"\n-> Resultado: {num1} - {num2} = {restar(num1, num2)}")
            elif opcion == '3':
                print(f"\n-> Resultado: {num1} * {num2} = {multiplicar(num1, num2)}")
            elif opcion == '4':
                print(f"\n-> Resultado: {num1} / {num2} = {dividir(num1, num2)}")
        else:
            print("Esa opción no existe, vacílate bien el menú.")
            
        print("\n" + "-"*30)

# Aquí se corre el beta
if __name__ == "__main__":
    calculadora()