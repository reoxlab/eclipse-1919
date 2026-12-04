"""Números de la física del eclipse de 1919 y la desviación de la luz.

Todas las desviaciones se calculan con la fórmula de la relatividad
general para un rayo que pasa a una distancia b de una masa M:

    theta = 4 * G * M / (c**2 * b)          (relatividad general)
    theta_newton = 2 * G * M / (c**2 * b)   (predicción newtoniana, la mitad)

Unidades: masas en kg, distancias en metros, ángulos en radianes salvo
que se diga lo contrario; en pantalla se muestran en segundos de arco
(1 segundo de arco = 1/3600 de grado).
"""

import math

# Constante de gravitación universal (CODATA 2018) en m3 kg-1 s-2.
G_M3_KG_S2 = 6.67430e-11
# Masa del Sol (IAU 2015, valor nominal) en kg.
M_SOL_KG = 1.98847e30
# Radio del Sol (IAU 2015, valor nominal) en metros.
R_SOL_M = 6.9634e8
# Velocidad de la luz en el vacío, exacta (SI), en m/s.
C_M_S = 299792458.0

# Segundos de arco que hay en un radián.
ARCSEC_POR_RAD = 180.0 / math.pi * 3600.0

# --- Valores medidos en 1919 (Dyson, Eddington y Davidson, 1920) ---
# Desviación reducida al limbo solar, en segundos de arco, con su
# error probable. Sobral (Brasil), cielo despejado; Príncipe (África),
# con nubes. Ver docs/modelo.md para las fuentes.
SOBRAL_ARCSEC = 1.98
SOBRAL_ERROR_ARCSEC = 0.12
PRINCIPE_ARCSEC = 1.61
PRINCIPE_ERROR_ARCSEC = 0.30

# Fecha del eclipse total de Sol (29 de mayo de 1919) y fechas de los
# titulares históricos que se citan en el vídeo.
FECHA_ECLIPSE = "29 de mayo de 1919"
FECHA_THE_TIMES = "7 de noviembre de 1919"
FECHA_NYT = "10 de noviembre de 1919"


def radianes_a_arcsec(angulo_rad):
    """Convierte un ángulo de radianes a segundos de arco.

    Parámetros:
        angulo_rad: ángulo en radianes (debe ser finito).
    Devuelve:
        Ángulo en segundos de arco.
    """
    return angulo_rad * ARCSEC_POR_RAD


def deflexion_rg_rad(parametro_impacto_m, masa_kg=M_SOL_KG):
    """Devuelve la desviación de un rayo de luz según la relatividad general.

    Parámetros:
        parametro_impacto_m: distancia de máximo acercamiento del rayo
            al centro de la masa, en metros (debe ser positiva).
        masa_kg: masa que desvía la luz, en kg (por defecto, el Sol).
    Devuelve:
        Ángulo de desviación total en radianes (theta = 4GM/(c^2 b)).
    Supuestos:
        Campo débil (b mucho mayor que el radio de Schwarzschild) y rayo
        que viene del infinito y se aleja al infinito; es la aproximación
        de primer orden, válida sobradamente para el Sol.
    """
    if parametro_impacto_m <= 0:
        raise ValueError("el parámetro de impacto debe ser positivo")
    if masa_kg <= 0:
        raise ValueError("la masa debe ser positiva")
    return 4.0 * G_M3_KG_S2 * masa_kg / (C_M_S ** 2 * parametro_impacto_m)


def deflexion_newton_rad(parametro_impacto_m, masa_kg=M_SOL_KG):
    """Devuelve la desviación de un rayo de luz según la física de Newton.

    Parámetros:
        parametro_impacto_m: distancia de máximo acercamiento del rayo
            al centro de la masa, en metros (debe ser positiva).
        masa_kg: masa que desvía la luz, en kg (por defecto, el Sol).
    Devuelve:
        Ángulo de desviación total en radianes (theta = 2GM/(c^2 b)),
        exactamente la mitad del valor de la relatividad general.
    Supuestos:
        Los mismos que en deflexion_rg_rad; aquí solo actúa la parte
        temporal de la métrica (equivalencia), sin la curvatura espacial.
    """
    if parametro_impacto_m <= 0:
        raise ValueError("el parámetro de impacto debe ser positivo")
    if masa_kg <= 0:
        raise ValueError("la masa debe ser positiva")
    return 2.0 * G_M3_KG_S2 * masa_kg / (C_M_S ** 2 * parametro_impacto_m)


def deflexion_limbo_solar_arcsec():
    """Devuelve las dos predicciones para un rayo que roza el limbo solar.

    Devuelve:
        Dict con la desviación de la relatividad general y la newtoniana
        en segundos de arco (1,75 y 0,87, respectivamente), más el cociente
        entre ambas (2,0).
    """
    rg = radianes_a_arcsec(deflexion_rg_rad(R_SOL_M))
    nw = radianes_a_arcsec(deflexion_newton_rad(R_SOL_M))
    return {"rg_arcsec": rg, "newton_arcsec": nw, "cociente": rg / nw}


def desviacion_entre_medida_y_prediccion(medida_arcsec, prediccion_arcsec):
    """Devuelve la diferencia relativa entre una medida y una predicción.

    Parámetros:
        medida_arcsec: valor medido en segundos de arco.
        prediccion_arcsec: valor predicho en segundos de arco.
    Devuelve:
        Diferencia relativa en tanto por ciento: 100 * (medida - predicción)
        / predicción. Positiva si la medida supera la predicción.
    """
    if prediccion_arcsec == 0:
        raise ValueError("la predicción no puede ser cero")
    return 100.0 * (medida_arcsec - prediccion_arcsec) / prediccion_arcsec


def resumen_casos():
    """Devuelve un dict con todos los números que se muestran en el vídeo.

    Devuelve:
        Dict con las predicciones (RG y Newton) en el limbo solar, los
        valores medidos en Sobral y Príncipe con sus errores, las
        diferencias relativas de cada medida con la predicción de Einstein
        y las fechas del eclipse y de los titulares.
    """
    limbo = deflexion_limbo_solar_arcsec()
    return {
        "rg_arcsec": limbo["rg_arcsec"],
        "newton_arcsec": limbo["newton_arcsec"],
        "cociente_rg_newton": limbo["cociente"],
        "sobral_arcsec": SOBRAL_ARCSEC,
        "sobral_error_arcsec": SOBRAL_ERROR_ARCSEC,
        "principe_arcsec": PRINCIPE_ARCSEC,
        "principe_error_arcsec": PRINCIPE_ERROR_ARCSEC,
        "sobral_vs_rg_pct": desviacion_entre_medida_y_prediccion(
            SOBRAL_ARCSEC, limbo["rg_arcsec"]),
        "principe_vs_rg_pct": desviacion_entre_medida_y_prediccion(
            PRINCIPE_ARCSEC, limbo["rg_arcsec"]),
        "fecha_eclipse": FECHA_ECLIPSE,
        "fecha_the_times": FECHA_THE_TIMES,
        "fecha_nyt": FECHA_NYT,
    }


# --- Textos en pantalla ---
# Lista única con TODOS los textos que aparecen en el vídeo (títulos,
# pies, etiquetas y citas históricas). Los tests la usan para comprobar
# que no hay inglés fuera de las citas históricas y que todos los
# caracteres aparecen en el mapa de glifos de Montserrat (la fuente no
# trae la theta griega, así que la ecuación se escribe con la palabra
# «Desviación» en vez del símbolo θ).
# Las citas históricas en inglés van marcadas con (cita histórica).

TEXTOS_EN_PANTALLA = [
    # Marca.
    "REOX LAB",
    "Ciencia y tecnología sin humo",
    # Escena 1: portada.
    "LA LUZ NO TIENE MASA.",
    "¿POR QUÉ LA GRAVEDAD",
    "LA DESVÍA?",
    "Sin masa… y aun así se dobla.",
    # Escena 2: el Sol curva el espacio.
    "EL SOL CURVA EL ESPACIO",
    "Y EL TIEMPO",
    "La luz sigue recta…",
    "por un espacio que ya no es recto.",
    "curvatura exagerada",
    "SOL",
    "TIERRA",
    # Escena 3: el eclipse.
    "29 DE MAYO DE 1919",
    "DURANTE UN ECLIPSE TOTAL",
    "La Luna tapa el Sol…",
    "y aparecen las estrellas de al lado.",
    "LUNA",
    # Escena 4: las estrellas fuera de lugar.
    "LAS ESTRELLAS ESTABAN",
    "FUERA DE LUGAR",
    "DONDE DEBERÍAN ESTAR",
    "DONDE SE VIERON",
    "ESTRELLA",
    "Su luz roza el Sol y llega torcida.",
    # Escena 5: los números.
    "EINSTEIN DECÍA: 1,75″",
    "NEWTON DECÍA: 0,87″",
    "Desviación = 4 · G · M / (c² · R)",
    "El Sol desvía la luz el doble",
    "de lo que predice Newton.",
    "SOBRAL · 1,98″ ± 0,12″",
    "PRÍNCIPE · 1,61″ ± 0,30″",
    "Medido en 1919, en dos continentes.",
    # Escena 6: geodésicas.
    "NUNCA ES UNA ATRACCIÓN",
    "La luz no siente ninguna fuerza.",
    "Sigue la línea más recta posible:",
    "una geodésica.",
    # Escena 7: los periódicos (citas históricas en inglés).
    "REVOLUTION IN SCIENCE.",  # cita histórica: The Times, 1919
    "NEW THEORY OF THE UNIVERSE.",  # cita histórica: The Times, 1919
    "NEWTONIAN IDEAS OVERTHROWN.",  # cita histórica: The Times, 1919
    "The Times · Londres",  # nombre propio del periódico
    "LIGHTS ALL ASKEW IN THE HEAVENS",  # cita histórica: New York Times, 1919
    "EINSTEIN THEORY TRIUMPHS",  # cita histórica: New York Times, 1919
    "New York Times",  # nombre propio del periódico
    "FAMOSO DE LA NOCHE A LA MAÑANA",
    "El 6 de noviembre de 1919",
    "se anunció el resultado en Londres.",
    # Escena 8: cierre.
    "LA LUZ NO TIENE MASA.",
    "PERO EL ESPACIO SÍ SE DOBLA.",
    "1,75″ frente a 0,87″:",
    "Einstein tenía razón.",
    # Escena 9: tarjeta de suscripción (solo al final del vídeo).
    "Suscríbete",
    "@reoxlab",
]

# Textos en inglés permitidos: solo las citas históricas de los
# periódicos de 1919 y los nombres propios de esos periódicos.
TEXTOS_INGLES_PERMITIDOS = {
    "REVOLUTION IN SCIENCE.",
    "NEW THEORY OF THE UNIVERSE.",
    "NEWTONIAN IDEAS OVERTHROWN.",
    "LIGHTS ALL ASKEW IN THE HEAVENS",
    "EINSTEIN THEORY TRIUMPHS",
    "The Times · Londres",
    "New York Times",
}
