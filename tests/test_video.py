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
