import sorteos_ejem  # registra los ejemplos para no repetirlos
import sorteos_memoria
from datetime import datetime

from sorteo import LugarEmision, PrimerPremio, REGLAS, SegundoPremio, Sorteo, TercerPremio, TipoSorteo

TIPOS_DE_SORTEO = {1: "Dominical", 2: "Extraordinario", 3: "Gordito del Zodiaco", 4: "Miercolito"}
MIERCOLES = 2
DOMINGO = 6


def ingresar_sorteos():
    print("Ingresar sorteo manualmente")
    while True:
        sorteo = ingresar_sorteo()
        sorteos_memoria.sorteos.append(sorteo)
        sorteos_memoria.guardar()
        print("Sorteo ingresado.")
        print(sorteo)
        if not preguntar_si_quiere_ingresar_otro():
            return


def ingresar_sorteo():
    tipo = pedir_tipo()
    reglas = REGLAS[tipo]
    ultimo_del_tipo = Sorteo.ultimo_de_tipo(tipo)
    if ultimo_del_tipo is None:
        print("Todavia no se ha jugado un sorteo " + tipo.value + ".")
    else:
        print("El ultimo sorteo " + tipo.value + " jugado es el numero " + str(ultimo_del_tipo.numero_de_sorteo) + " el dia " + ultimo_del_tipo.fecha.strftime("%d/%m/%Y") + ".")
    numero_de_sorteo = pedir_numero_de_sorteo(tipo)
    ultimo_jugado = Sorteo.ultimo_jugado()
    if ultimo_jugado is None:
        print("Todavia no se ha jugado ningun sorteo.")
    else:
        print("El ultimo sorteo se jugo el " + ultimo_jugado.fecha.strftime("%d/%m/%Y") + ", fue " + ultimo_jugado.tipo.value.lower() + " y su numero fue " + str(ultimo_jugado.numero_de_sorteo) + ".")
    fecha = pedir_fecha(tipo, numero_de_sorteo)
    primer_premio = PrimerPremio(
        pedir_numero("primer premio", reglas.digitos[0]),
        pedir_lugares("primer premio"),
        pedir_letras(),
        pedir_entero("la serie", reglas.serie_min, reglas.serie_max),
        pedir_entero("el folio", reglas.folio_min, reglas.folio_max),
    )
    segundo_premio = SegundoPremio(
        pedir_numero("segundo premio", reglas.digitos[1]),
        pedir_lugares("segundo premio"),
    )
    tercer_premio = TercerPremio(
        pedir_numero("tercer premio", reglas.digitos[2]),
        pedir_lugares("tercer premio"),
    )
    return Sorteo(tipo, numero_de_sorteo, fecha, primer_premio, segundo_premio, tercer_premio)


def pedir_tipo():
    print("Tipos de Sorteo:")
    for numero, nombre in TIPOS_DE_SORTEO.items():
        print(str(numero) + ". " + nombre)
    while True:
        opcion = input("Seleccione el tipo de sorteo: ").strip()
        if opcion not in {"1", "2", "3", "4"}:
            print("Opcion no valida, ingrese nuevamente.")
            continue
        return TipoSorteo.desde(TIPOS_DE_SORTEO[int(opcion)])


def pedir_numero_de_sorteo(tipo):
    while True:
        texto = input("Ingrese el numero de sorteo: ").strip()
        if not texto.isdigit() or int(texto) < 1:
            print("El numero de sorteo no es valido, ingrese nuevamente.")
            continue
        numero_de_sorteo = int(texto)
        try:
            Sorteo.por_tipo_y_numero(tipo, numero_de_sorteo)
        except ValueError:
            return numero_de_sorteo
        print("Ya existe un sorteo con ese tipo y numero, ingrese nuevamente.")


def pedir_fecha(tipo, numero_de_sorteo):
    while True:
        texto = input("Ingrese la fecha en este formato dd/mm/yyyy: ").strip()
        try:
            fecha = datetime.strptime(texto, "%d/%m/%Y").date()
        except ValueError:
            print("La fecha debe tener el formato dd/mm/yyyy, ingrese nuevamente.")
            continue
        if tipo is TipoSorteo.MIERCOLITO and fecha.weekday() != MIERCOLES:
            print("La fecha del miercolito debe ser un miercoles, ingrese nuevamente.")
            continue
        if tipo is TipoSorteo.DOMINICAL and fecha.weekday() != DOMINGO:
            print("La fecha del dominical debe ser un domingo, ingrese nuevamente.")
            continue
        try:
            Sorteo.por_fecha(fecha)
        except ValueError:
            pass
        else:
            print("Ya existe un sorteo en esa fecha, ingrese nuevamente.")
            continue
        try:
            Sorteo._validar_orden_de_fecha(tipo, numero_de_sorteo, fecha)
        except ValueError as error:
            print(str(error) + " Ingrese nuevamente.")
            continue
        return fecha


def pedir_numero(nombre, digitos):
    while True:
        texto = input("Ingrese el numero del " + nombre + " (" + str(digitos) + " digitos): ").strip()
        if not texto.isdigit() or len(texto) != digitos:
            print("El " + nombre + " debe tener " + str(digitos) + " cifras, ingrese nuevamente.")
            continue
        return texto


def pedir_lugares(nombre):
    print("Lugares de emision del " + nombre + ":")
    lugares = list(LugarEmision)
    for indice, lugar in enumerate(lugares, start=1):
        print(str(indice) + ". " + str(lugar))
    while True:
        texto = input("Ingrese uno o mas lugares separados por coma: ").strip()
        partes = [parte.strip() for parte in texto.split(",") if parte.strip()]
        if not partes:
            print("Cada premio necesita al menos un lugar de emision, ingrese nuevamente.")
            continue
        try:
            elegidos = tuple(interpretar_lugar(parte, lugares) for parte in partes)
        except ValueError:
            print("Lugar de emision desconocido, ingrese nuevamente.")
            continue
        if len(set(elegidos)) != len(elegidos):
            print("Un premio no puede repetir el lugar de emision, ingrese nuevamente.")
            continue
        return elegidos


def interpretar_lugar(parte, lugares):
    if parte.isdigit():
        indice = int(parte)
        if 1 <= indice <= len(lugares):
            return lugares[indice - 1]
        raise ValueError
    return LugarEmision.desde(parte)


def pedir_letras():
    while True:
        texto = input("Ingrese las letras del primer premio (4 letras de la A a la D): ").strip().upper()
        if len(texto) != 4 or any(letra not in "ABCD" for letra in texto):
            print("Las letras del primer premio deben ser 4 cifras de la A a la D, ingrese nuevamente.")
            continue
        return texto


def pedir_entero(nombre, minimo, maximo):
    while True:
        texto = input("Ingrese " + nombre + " (del " + str(minimo) + " al " + str(maximo) + "): ").strip()
        if not texto.isdigit() or not minimo <= int(texto) <= maximo:
            print(nombre.capitalize() + " debe estar entre " + str(minimo) + " y " + str(maximo) + ", ingrese nuevamente.")
            continue
        return int(texto)


def preguntar_si_quiere_ingresar_otro():
    while True:
        respuesta = input("Desea ingresar otro sorteo? (si/no): ").strip().lower()
        if respuesta == "si":
            return True
        if respuesta == "no":
            return False
        print("Opcion no valida, ingrese nuevamente.")


if __name__ == "__main__":
    ingresar_sorteos()
