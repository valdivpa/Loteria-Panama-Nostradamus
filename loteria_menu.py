from datetime import date, datetime

from sorteo import Sorteo


def mostrar_bienvenida():
    creador = "valdivpa"
    nombre_del_app = "Loteria Nostradamus Predictor Panama"
    mensaje_de_bienvenida = "Bienvenidos a " + nombre_del_app + " en donde analizamos las probabilidades de que tu numero salga en el proximo sorteo\n" + "Creado por " + creador + "."
    print(mensaje_de_bienvenida)


def mostrar_despedida():
    print("Gracias por usar Loteria Nostradamus Predictor Panama. Hasta pronto.")


def mostrar_menu():
    while True:
        opcion_buscar = input("Seleccione 1 para buscar por Tipo y Numero de Sorteo o 2 para buscar por Fecha Exacta: ").strip()
        if opcion_buscar == "1":
            return buscar_por_tipo_y_numero_de_sorteo()
        if opcion_buscar == "2":
            return buscar_por_fecha_exacta()
        print("Opcion no valida, ingrese nuevamente.")


def buscar_por_tipo_y_numero_de_sorteo():
    print("Buscar por Tipo y Numero de Sorteo")
    tipos_de_sorteo = {1: "Dominical", 2: "Extraordinario", 3: "Gordito del Zodiaco", 4: "Miercolito"}
    print("Tipos de Sorteo:")
    for numero, nombre in tipos_de_sorteo.items():
        print(str(numero) + ". " + nombre)
    while True:
        opcion_tipo_sorteo = input("Seleccione el tipo de sorteo: ").strip()
        if opcion_tipo_sorteo not in {"1", "2", "3", "4"}:
            print("Opcion no valida, ingrese nuevamente.")
            continue
        tipo_de_sorteo = tipos_de_sorteo[int(opcion_tipo_sorteo)]
        ultimo = Sorteo.ultimo_de_tipo(tipo_de_sorteo)
        if ultimo is None:
            print("Todavia no se ha jugado un sorteo " + tipo_de_sorteo + ".")
            continue
        print("El ultimo sorteo " + tipo_de_sorteo + " jugado es el numero " + str(ultimo.numero_de_sorteo) + " el dia " + ultimo.fecha.strftime("%d/%m/%Y") + ".")
        numero_de_sorteo = pedir_numero_de_sorteo(tipo_de_sorteo, ultimo.numero_de_sorteo)
        return tipo_de_sorteo, numero_de_sorteo


def pedir_numero_de_sorteo(tipo_de_sorteo, ultimo_numero):
    while True:
        texto = input("Ingrese el numero de sorteo: ").strip()
        if not texto.isdigit() or int(texto) < 1:
            print("El numero de sorteo no es valido, ingrese nuevamente.")
            continue
        numero_de_sorteo = int(texto)
        if numero_de_sorteo > ultimo_numero:
            print("El numero de sorteo es mayor al ultimo sorteo jugado, ingrese nuevamente.")
            continue
        try:
            Sorteo.por_tipo_y_numero(tipo_de_sorteo, numero_de_sorteo)
        except ValueError:
            print("No hay un sorteo con ese tipo y numero, ingrese nuevamente.")
            continue
        return numero_de_sorteo


def buscar_por_fecha_exacta():
    ultimo = Sorteo.ultimo_jugado()
    if ultimo is None:
        print("Todavia no se ha jugado ningun sorteo.")
    else:
        print("El ultimo sorteo se jugo el " + ultimo.fecha.strftime("%d/%m/%Y") + ", fue " + ultimo.tipo.value.lower() + " y su numero fue " + str(ultimo.numero_de_sorteo) + ".")
    while True:
        fecha_exacta = input("Ingrese la fecha exacta en este formato dd/mm/yyyy: ").strip()
        try:
            fecha = datetime.strptime(fecha_exacta, "%d/%m/%Y").date()
        except ValueError:
            print("La fecha no es valida, ingrese nuevamente.")
            continue
        if fecha > date.today():
            print("La fecha es mayor a la fecha actual, ingrese una fecha menor a la fecha actual.")
            continue
        try:
            Sorteo.por_fecha(fecha)
        except ValueError:
            print("No hay un sorteo en esa fecha, ingrese nuevamente.")
            continue
        return fecha


def preguntar_si_quiere_ver_otro():
    while True:
        respuesta = input("Desea ver otro sorteo? (si/no): ").strip().lower()
        if respuesta == "si":
            return True
        if respuesta == "no":
            return False
        print("Opcion no valida, ingrese nuevamente.")
