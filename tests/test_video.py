"""Tests del render: duración, tamaño de fotograma y contenido."""

import numpy as np
import pytest

import video_pygame as vp


def test_duracion_total_entre_30_y_45_segundos():
    """El vídeo dura entre 30 y 45 segundos, como pide el encargo."""
    assert 30 <= vp.DURACION <= 45
    assert vp.DURACION == sum(d for _, d, _ in vp.ESCENAS)


def test_escenas_en_orden_y_con_nombre():
    """Las ocho escenas están en el orden narrativo del original."""
    nombres = [nombre for nombre, _, _ in vp.ESCENAS]
    assert nombres == [
        "titulo", "sol-curvo", "eclipse", "estrellas",
        "numeros", "geodesica", "periodicos", "cierre", "suscripcion",
    ]


def test_fotograma_tamano_1080x1920():
    """Cada fotograma mide 1080×1920 píxeles (vertical 9:16)."""
    surf = vp.fotograma_en(2.0)
    assert surf.get_size() == (vp.ANCHO, vp.ALTO)
    assert (vp.ANCHO, vp.ALTO) == (1080, 1920)


@pytest.mark.parametrize("segundo", [2, 6, 12, 18, 24, 29, 34, 39, 42])
def test_fotogramas_no_vacios(segundo):
    """Los fotogramas de cada escena tienen contenido (no son fondo plano)."""
    surf = vp.fotograma_en(float(segundo))
    arr = np.frombuffer(surf.get_buffer().raw, dtype=np.uint8)
    arr = arr.reshape(vp.ALTO, vp.ANCHO, 4)[:, :, :3].astype(float)
    # Desviación típica alta = hay dibujo (texto, Sol, retícula...).
    assert arr.std() > 15, f"fotograma {segundo}s casi plano (std={arr.std():.1f})"


def test_extraer_fotogramas_escribe_png(tmp_path):
    """La extracción de fotogramas escribe PNG legibles de 1080×1920."""
    rutas = vp.extraer_fotogramas([2.0, 24.0], tmp_path)
    assert len(rutas) == 2
    for ruta in rutas:
        assert ruta.exists()
        assert ruta.stat().st_size > 10_000
        import pygame
        img = pygame.image.load(str(ruta))
        assert img.get_size() == (1080, 1920)


def test_colores_de_marca_definidos():
    """La paleta Reox Lab está definida con los valores del encargo."""
    assert vp.VINO == "#80001E"
    assert vp.DORADO == "#CCA757"
    assert vp.FONDO == "#131315"


def _distancia(punto, otro):
    """Devuelve la distancia en píxeles entre dos puntos (x, y)."""
    return ((punto[0] - otro[0]) ** 2 + (punto[1] - otro[1]) ** 2) ** 0.5


def _separacion_angular_desde_tierra(punto, tierra, centro_sol):
    """Devuelve la separación angular, en grados, entre un punto y el Sol.

    Parámetros:
        punto: punto observado (x, y) en píxeles.
        tierra: posición del observador (x, y) en píxeles.
        centro_sol: centro del Sol (x, y) en píxeles.
    Devuelve:
        Ángulo absoluto entre la dirección Tierra-punto y la dirección
        Tierra-Sol, en grados (siempre positivo).
    """
    import math
    ang_punto = math.atan2(-(punto[1] - tierra[1]), punto[0] - tierra[0])
    ang_sol = math.atan2(-(centro_sol[1] - tierra[1]),
                         centro_sol[0] - tierra[0])
    return abs(math.degrees(ang_punto - ang_sol))


def test_estrellas_aparente_mas_lejos_del_sol_que_verdadera():
    """La aparente queda más alejada del Sol que la verdadera.

    La gravedad desplaza la imagen aparente hacia afuera del Sol, no
    hacia adentro: en píxeles desde el centro del Sol y en separación
    angular vista desde la Tierra, la aparente supera a la verdadera.
    """
    geo = vp.geometria_estrellas()
    centro = geo["centro_sol"]
    assert _distancia(geo["aparente"], centro) > \
        _distancia(geo["verdadera"], centro) + 50
    assert _separacion_angular_desde_tierra(
        geo["aparente"], geo["tierra"], centro) > \
        _separacion_angular_desde_tierra(
            geo["verdadera"], geo["tierra"], centro)


def test_rayo_estrellas_sale_de_verdadera_roza_sol_y_llega_a_tierra():
    """El rayo sale de la verdadera, roza el Sol y llega a la Tierra.

    El primer punto del rayo es la posición verdadera (no la aparente)
    y el último cae sobre la Tierra; ningún punto del rayo cruza el
    disco solar, y el más cercano pasa rozando el limbo.
    """
    geo = vp.geometria_estrellas()
    puntos = geo["puntos_rayo"]
    assert puntos[0] == geo["verdadera"]
    assert _distancia(puntos[-1], geo["tierra"]) <= 55
    distancias = [_distancia(p, geo["centro_sol"]) for p in puntos]
    assert min(distancias) > geo["radio_sol"]
    assert min(distancias) < geo["radio_sol"] + 100


def test_aparente_sobre_prolongacion_del_tramo_final():
    """La aparente está sobre la prolongación recta del tramo final.

    La prolongación hacia atrás del tramo recto codo-Tierra pasa por
    la posición aparente (a menos de 6 px) y sigue más allá de ella.
    """
    import math
    geo = vp.geometria_estrellas()
    codo, llegada = geo["codo"], geo["llegada"]
    aparente, fin = geo["aparente"], geo["fin_prolongacion"]
    dx, dy = llegada[0] - codo[0], llegada[1] - codo[1]
    norma = math.hypot(dx, dy)
    ux, uy = dx / norma, dy / norma
    # Distancia de la aparente a la recta del tramo final.
    vx, vy = aparente[0] - codo[0], aparente[1] - codo[1]
    assert abs(vx * uy - vy * ux) < 6
    # La aparente queda del lado contrario a la Tierra respecto al codo.
    assert vx * ux + vy * uy < 0
    # La prolongación punteada termina más allá de la aparente.
    assert _distancia(fin, codo) > _distancia(aparente, codo)
