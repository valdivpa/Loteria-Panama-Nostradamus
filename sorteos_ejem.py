from sorteo import PrimerPremio, SegundoPremio, Sorteo, TercerPremio

sorteos = [
    Sorteo(
        "Miercolito",
        3092,
        "25/11/2026",
        PrimerPremio("3846", ["Panamá", "Bocas del Toro", "Coclé"], "BBDA", 19, 12),
        SegundoPremio("1448", "Panamá"),
        TercerPremio("1086", "Panamá"),
    ),
    Sorteo(
        "Dominical",
        5580,
        "29/11/2026",
        PrimerPremio("0664", ["Panamá", "Panamá Oeste", "Veraguas"], "CAAA", 6, 14),
        SegundoPremio("3973", ["Panamá", "Chiriquí", "Herrera"]),
        TercerPremio("0671", ["Panamá", "Panamá Oeste", "Colón"]),
    ),
    Sorteo(
        "Gordito del Zodiaco",
        416,
        "13/11/2026",
        PrimerPremio("8928", ["Colón", "Chiriquí", "Panamá"], "DBBC", 1, 1),
        SegundoPremio("90", "Panamá"),
        TercerPremio("81", "Panamá"),
    ),
    Sorteo(
        "Extraordinario",
        5548,
        "19/04/2026",
        PrimerPremio("75212", "Panamá", "ADAB", 2, 3),
        SegundoPremio("47253", "Panamá"),
        TercerPremio("85747", "Panamá"),
    ),
]
