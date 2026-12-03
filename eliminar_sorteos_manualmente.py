import sorteos_ejem  # registra los ejemplos
import sorteos_memoria
from datetime import date, datetime

from sorteo import Sorteo

TIPOS_DE_SORTEO = {1: "Dominical", 2: "Extraordinario", 3: "Gordito del Zodiaco", 4: "Miercolito"}


def eliminar_sorteos():
    print("Eliminar sorteo manualmente")
    while True:
        sorteo = pedir_sorteo_a_eliminar()
        quitar_sorteo(sorteo)
        print("Sorteo eliminado.")
        if not preguntar_si_quiere_eliminar_otro():
            return


def pedir_sorteo_a_eliminar():
    while True:
        opcion = input("Seleccione 1 para eliminar por Tipo y Numero de Sorteo o 2 para eliminar por Fecha Exacta: ").strip()
        if opcion == "1":
            return eliminar_por_tipo_y_numero()
        if opcion == "2":
            return eliminar_por_fecha_exacta()
        print("Opcion no valida, ingrese nuevamente.")


def eliminar_por_tipo_y_numero():
    print("Eliminar por Tipo y Numero de Sorteo")
    print("Tipos de Sorteo:")
    for numero, nombre in TIPOS_DE_SORTEO.items():
        print(str(numero) + ". " + nombre)
    while True:
        opcion = input("Seleccione el tipo de sorteo: ").strip()
        if opcion not in {"1", "2", "3", "4"}:
            print("Opcion no valida, ingrese nuevamente.")
            continue
        tipo_de_sorteo = TIPOS_DE_SORTEO[int(opcion)]
        ultimo = Sorteo.ultimo_de_tipo(tipo_de_sorteo)
        if ultimo is None:
            print("Todavia no se ha jugado un sorteo " + tipo_de_sorteo + ".")
            continue
        print("El ultimo sorteo " + tipo_de_sorteo + " jugado es el numero " + str(ultimo.numero_de_sorteo) + " el dia " + ultimo.fecha.strftime("%d/%m/%Y") + ".")
        return pedir_numero_de_sorteo(tipo_de_sorteo, ultimo.numero_de_sorteo)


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
            return Sorteo.por_tipo_y_numero(tipo_de_sorteo, numero_de_sorteo)
        except ValueError:
            print("No hay un sorteo con ese tipo y numero, ingrese nuevamente.")


def eliminar_por_fecha_exacta():
    ultimo = Sorteo.ultimo_jugado()
    if ultimo is None:
        print("Todavia no se ha jugado ningun sorteo.")
    else:
        print("El ultimo sorteo se jugo el " + ultimo.fecha.strftime("%d/%m/%Y") + ", fue " + ultimo.tipo.value.lower() + " y su numero fue " + str(ultimo.numero_de_sorteo) + ".")
    while True:
        texto = input("Ingrese la fecha exacta en este formato dd/mm/yyyy: ").strip()
        try:
            fecha = datetime.strptime(texto, "%d/%m/%Y").date()
        except ValueError:
            print("La fecha no es valida, ingrese nuevamente.")
            continue
        if fecha > date.today():
            print("La fecha es mayor a la fecha actual, ingrese una fecha menor a la fecha actual.")
            continue
        try:
            return Sorteo.por_fecha(fecha)
        except ValueError:
            print("No hay un sorteo en esa fecha, ingrese nuevamente.")


def quitar_sorteo(sorteo):
    sorteo.eliminar()
    if sorteo in sorteos_memoria.sorteos:
        sorteos_memoria.sorteos.remove(sorteo)
        sorteos_memoria.guardar()


def preguntar_si_quiere_eliminar_otro():
    while True:
        respuesta = input("Desea eliminar otro sorteo? (si/no): ").strip().lower()
        if respuesta == "si":
            return True
        if respuesta == "no":
            return False
        print("Opcion no valida, ingrese nuevamente.")


if __name__ == "__main__":
    eliminar_sorteos()
