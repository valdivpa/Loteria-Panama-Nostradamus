from pathlib import Path

from sorteo import PrimerPremio, SegundoPremio, Sorteo, TercerPremio

sorteos = [
]

def _texto_lugares(premio):
    if len(premio.lugares) == 1:
        return '"' + premio.lugares[0].value + '"'
    nombres = ", ".join('"' + lugar.value + '"' for lugar in premio.lugares)
    return "[" + nombres + "]"


def _texto_sorteo(sorteo):
    primer = sorteo.primer_premio
    segundo = sorteo.segundo_premio
    tercero = sorteo.tercer_premio
    return (
        "    Sorteo(\n"
        '        "' + sorteo.tipo.value + '",\n'
        "        " + str(sorteo.numero_de_sorteo) + ",\n"
        '        "' + sorteo.fecha.strftime("%d/%m/%Y") + '",\n'
        '        PrimerPremio("' + primer.numero + '", ' + _texto_lugares(primer) + ', "' + str(primer.letras) + '", ' + str(primer.serie) + ", " + str(primer.folio) + "),\n"
        '        SegundoPremio("' + segundo.numero + '", ' + _texto_lugares(segundo) + "),\n"
        '        TercerPremio("' + tercero.numero + '", ' + _texto_lugares(tercero) + "),\n"
        "    )"
    )


def guardar():
    """Escribe los sorteos ingresados en este archivo."""
    bloques = ",\n".join(_texto_sorteo(sorteo) for sorteo in sorteos)
    if bloques:
        bloques = bloques + ",\n"
    contenido = (
        "from pathlib import Path\n\n"
        "from sorteo import PrimerPremio, SegundoPremio, Sorteo, TercerPremio\n\n"
        "sorteos = [\n"
        + bloques
        + "]\n\n"
    )
    ruta = Path(__file__)
    inicio_funciones = ruta.read_text(encoding="utf-8").split("def _texto_lugares", 1)[1]
    ruta.write_text(contenido + "def _texto_lugares" + inicio_funciones, encoding="utf-8")
