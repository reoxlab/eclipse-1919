"""Tests del texto en pantalla: solo español salvo citas históricas.

Lección del proyecto hermano wifi-es-luz: un símbolo escrito con su
nombre en letras («lambda») obligó a re-renderizar. Aquí se comprueba
que ningún texto usa palabras inglesas fuera de las citas históricas y
que todos los caracteres existen en Montserrat (que no trae la theta).
"""

import re

import pytest

from eclipse_1919.fisica import TEXTOS_EN_PANTALLA, TEXTOS_INGLES_PERMITIDOS

# Palabras inglesas que no deben aparecer fuera de las citas históricas.
PALABRAS_INGLESAS_PROHIBIDAS = {
    "the", "light", "science", "theory", "new", "revolution", "universe",
    "newtonian", "ideas", "overthrown", "lights", "askew", "heavens",
    "triumphs", "times", "york", "mass", "gravity", "bend",
    # Nota: «einstein» no va aquí: es nombre propio, igual en español.
    "star", "earth", "sun", "moon", "space", "time", "straight",
    "never", "pull", "famous", "overnight", "where", "they", "should", "be",
    "wrong", "place", "during",
    # Nota: «eclipse» y «total» no van aquí: son también palabras españolas.
}


def _palabras(texto):
    """Devuelve las palabras en minúsculas de un texto.

    Parámetros:
        texto: cadena a tokenizar.
    Devuelve:
        Lista de palabras (solo letras, en minúsculas).
    """
    return re.findall(r"[a-záéíóúñü]+", texto.lower())


def test_sin_ingles_fuera_de_citas():
    """Ningún texto fuera de la lista blanca contiene palabras inglesas."""
    for texto in TEXTOS_EN_PANTALLA:
        if texto in TEXTOS_INGLES_PERMITIDOS:
            continue
        malas = PALABRAS_INGLESAS_PROHIBIDAS & set(_palabras(texto))
        assert not malas, f"inglés fuera de cita en {texto!r}: {malas}"


def test_citas_inglesas_son_solo_las_historicas():
    """Las citas en inglés son exactamente los titulares de 1919 y los nombres."""
    assert TEXTOS_INGLES_PERMITIDOS == {
        "REVOLUTION IN SCIENCE.",
        "NEW THEORY OF THE UNIVERSE.",
        "NEWTONIAN IDEAS OVERTHROWN.",
        "LIGHTS ALL ASKEW IN THE HEAVENS",
        "EINSTEIN THEORY TRIUMPHS",
        "The Times · Londres",
        "New York Times",
    }
    for texto in TEXTOS_INGLES_PERMITIDOS:
        assert texto in TEXTOS_EN_PANTALLA


def test_sin_nombres_de_simbolos_en_letras():
    """Ni «lambda» ni «theta» aparecen escritos en letras (lección wifi-es-luz)."""
    todo = "\n".join(TEXTOS_EN_PANTALLA).lower()
    assert "lambda" not in todo
    assert "theta" not in todo
    assert "θ" not in todo  # Montserrat no trae la theta: no se usa


def test_ecuacion_con_palabra_desviacion():
    """La ecuación se escribe con la palabra «Desviación», no con θ."""
    ecuaciones = [t for t in TEXTOS_EN_PANTALLA if "4 · G · M" in t]
    assert ecuaciones == ["Desviación = 4 · G · M / (c² · R)"]


def test_todos_los_glifos_existen_en_montserrat():
    """Cada carácter de los textos existe en el mapa de glifos de Montserrat.

    Si falta un glifo, pygame dibuja un cuadro vacío y el texto queda roto.
    """
    fontTools = pytest.importorskip("fontTools")
    from fontTools.ttLib import TTFont

    ruta = "/home/rixuko/.fonts/Montserrat-Variable.ttf"
    cmap = TTFont(ruta).getBestCmap()
    faltantes = set()
    for texto in TEXTOS_EN_PANTALLA:
        for ch in texto:
            if ch != " " and ord(ch) not in cmap:
                faltantes.add((texto, ch))
    assert not faltantes, f"glifos ausentes en Montserrat: {faltantes}"
