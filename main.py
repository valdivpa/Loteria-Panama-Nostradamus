import sorteos_ejem  # registra un ejemplo de cada tipo de sorteo
import sorteos_memoria  # registra los sorteos ingresados manualmente
from loteria_menu import mostrar_bienvenida, mostrar_despedida, mostrar_menu, preguntar_si_quiere_ver_otro
from sorteo import Sorteo


def main():
    mostrar_bienvenida()
    while True:
        consulta = mostrar_menu()
        if isinstance(consulta, tuple):
            tipo_de_sorteo, numero_de_sorteo = consulta
            sorteo = Sorteo.por_tipo_y_numero(tipo_de_sorteo, numero_de_sorteo)
        else:
            fecha_exacta = consulta
            sorteo = Sorteo.por_fecha(fecha_exacta)

        for nombre, valor in sorteo.caracteristicas():
            print(nombre + ": " + valor)

        if not preguntar_si_quiere_ver_otro():
            mostrar_despedida()
            return


if __name__ == "__main__":
    main()
