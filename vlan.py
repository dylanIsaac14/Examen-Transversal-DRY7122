while True:
    dato = input("Ingrese número de VLAN o S para salir: ")

    if dato.lower() == "s":
        print("Programa finalizado")
        break

    if not dato.isdigit():
        print("Error: debe ingresar un número.")
        continue

    vlan = int(dato)

    if vlan >= 1 and vlan <= 1005:
        print("La VLAN pertenece al rango NORMAL.")

    elif vlan >= 1006 and vlan <= 4094:
        print("La VLAN pertenece al rango EXTENDIDO.")

    else:
        print("La VLAN está fuera del rango válido.")
