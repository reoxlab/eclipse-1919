"""Anima «Eclipse 1919» y envía RGB a ffmpeg en modo headless.

Animación 2D con pygame (sin narración: texto completo en español en
pantalla; sin OpenFOAM: aquí no hay flujo que simular). Misma estructura
narrativa del reel original de @physicsgene (Instagram DfdMfQKxWV8,
7 nov 2026), con diseño Reox Lab y con los números que el original no
tiene: 1,75 segundos de arco frente a 0,87, y las medidas de Sobral y
Príncipe de 1919.
"""

import argparse
from functools import lru_cache
import math
import os
from pathlib import Path
import sys

import numpy as np

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

# Añade src/ al path para importar la física sin instalar el paquete.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from eclipse_1919.fisica import resumen_casos  # noqa: E402

ANCHO, ALTO, FPS = 1080, 1920, 30
FONDO = "#131315"
VINO = "#80001E"
DORADO = "#CCA757"
BLANCO = "#F8F3EA"
SUAVE = "#BFBBC4"
AMARILLO = "#FFD23F"
NARANJA = "#FF9E2C"
LILA = "#B388FF"
AZUL = "#6EC6FF"
AZUL_OSCURO = "#3D5AFE"
VERDE_TIERRA = "#4CAF7D"
ROJO = "#FF6B6B"
GRIS = "#8A8A93"
PERGAMINO = "#F4EBD8"
TINTA = "#1A1A1A"
FUENTE = "/home/rixuko/.fonts/Montserrat-Variable.ttf"

R = resumen_casos()


def _color(hexadecimal):
    """Convierte un color #RRGGBB en tupla RGB para pygame.

    Parámetros:
        hexadecimal: color en formato "#RRGGBB".
    Devuelve:
        Tupla (r, g, b) con valores de 0 a 255.
    """
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


@lru_cache(maxsize=None)
def cargar_fuente(tam):
    """Devuelve una fuente Montserrat del tamaño pedido.

    Parámetros:
        tam: tamaño en puntos.
    Devuelve:
        pygame.font.Font con Montserrat, o la fuente por defecto si el
        archivo no existe en esta máquina.
    """
    if Path(FUENTE).exists():
        fuente = pygame.font.Font(FUENTE, tam)
    else:
        fuente = pygame.font.Font(None, tam)
    if tam >= 48:
        fuente.set_bold(True)
    return fuente


def dividir_texto(texto, fuente, ancho_max):
    """Divide un texto en líneas que quepan en ancho_max píxeles.

    Parámetros:
        texto: cadena a dividir (sin saltos de línea).
        fuente: fuente pygame con la que se mide.
        ancho_max: ancho máximo en píxeles por línea.
    Devuelve:
        Lista de líneas (cadenas).
    """
    palabras = texto.split()
    lineas, actual = [], ""
    for palabra in palabras:
        prueba = f"{actual} {palabra}".strip()
        if fuente.size(prueba)[0] <= ancho_max:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


def dibujar_texto(surf, texto, tam, color, x_centro, y, ancho_max=960,
                  interlineado=1.25):
    """Dibuja un texto centrado en x_centro, con salto de línea automático.

    Parámetros:
        surf: superficie pygame donde dibujar.
        texto: texto (puede llevar saltos de línea con \\n).
        tam: tamaño de fuente en puntos.
        color: color en formato #RRGGBB.
        x_centro: coordenada x del centro del bloque.
        y: coordenada y superior del bloque.
        ancho_max: ancho máximo del bloque en píxeles.
        interlineado: factor de interlineado.
    Devuelve:
        Coordenada y justo debajo del bloque dibujado.
    """
    fuente = cargar_fuente(tam)
    yy = y
    for parrafo in texto.split("\n"):
        for linea in dividir_texto(parrafo, fuente, ancho_max):
            img = fuente.render(linea, True, _color(color))
            xx = x_centro - img.get_width() // 2
            surf.blit(img, (xx, yy))
            yy += int(tam * interlineado)
    return yy


def cabecera(surf):
    """Dibuja la banda superior vino con la marca Reox Lab.

    Parámetros:
        surf: superficie pygame donde dibujar.
    """
    pygame.draw.rect(surf, _color(VINO), (0, 0, ANCHO, 104))
    fuente = cargar_fuente(64)
    img = fuente.render("REOX LAB", True, _color(BLANCO))
    surf.blit(img, (48, 18))
    fuente2 = cargar_fuente(30)
    img2 = fuente2.render("Ciencia y tecnología sin humo", True, _color(DORADO))
    surf.blit(img2, (ANCHO - 48 - img2.get_width(), 34))


def pie(surf, texto):
    """Dibuja el texto explicativo de la escena en la parte inferior.

    Parámetros:
        surf: superficie pygame donde dibujar.
        texto: texto explicativo (puede llevar saltos de línea).
    """
    dibujar_texto(surf, texto, 40, BLANCO, ANCHO // 2, ALTO - 300, 960, 1.3)


def dibujar_brillo(surf, cx, cy, radio, color, alfa_max=90):
    """Dibuja un halo circular difuminado alrededor de un punto.

    Parámetros:
        surf: superficie pygame donde dibujar.
        cx, cy: centro del halo en píxeles.
        radio: radio exterior del halo en píxeles.
        color: color en formato #RRGGBB.
        alfa_max: opacidad máxima (0-255) en el centro.
    """
    capa = pygame.Surface((radio * 2, radio * 2), pygame.SRCALPHA)
    for i in range(12, 0, -1):
        alfa = int(alfa_max * (1 - i / 12.0) ** 2)
        pygame.draw.circle(capa, _color(color) + (alfa,),
                           (radio, radio), int(radio * i / 12.0))
    surf.blit(capa, (cx - radio, cy - radio))


def dibujar_sol(surf, cx, cy, radio):
    """Dibuja el Sol: disco naranja-amarillo con halo.

    Parámetros:
        surf: superficie pygame donde dibujar.
        cx, cy: centro del Sol en píxeles.
        radio: radio del disco solar en píxeles.
    """
    dibujar_brillo(surf, cx, cy, int(radio * 1.9), NARANJA, 70)
    pygame.draw.circle(surf, _color(NARANJA), (cx, cy), radio)
    pygame.draw.circle(surf, _color(AMARILLO), (cx, cy), int(radio * 0.72))


def dibujar_luna(surf, cx, cy, radio, con_corona=False):
    """Dibuja la Luna: disco casi negro, con corona si hay eclipse total.

    Parámetros:
        surf: superficie pygame donde dibujar.
        cx, cy: centro de la Luna en píxeles.
        radio: radio del disco lunar en píxeles.
        con_corona: si es True, dibuja la corona blanca del eclipse total.
    """
    if con_corona:
        dibujar_brillo(surf, cx, cy, int(radio * 1.55), BLANCO, 60)
        # Rayos de la corona: líneas cortas radiales.
        for k in range(24):
            ang = 2 * math.pi * k / 24.0
            x0 = cx + int(math.cos(ang) * radio * 1.05)
            y0 = cy + int(math.sin(ang) * radio * 1.05)
            x1 = cx + int(math.cos(ang) * radio * 1.35)
            y1 = cy + int(math.sin(ang) * radio * 1.35)
            pygame.draw.line(surf, _color(BLANCO), (x0, y0), (x1, y1), 4)
    pygame.draw.circle(surf, _color("#0A0A0C"), (cx, cy), radio)
    pygame.draw.circle(surf, _color(SUAVE), (cx, cy), radio, 3)


def dibujar_estrella(surf, x, y, radio, color=BLANCO):
    """Dibuja una estrella de cuatro puntas con un punto brillante.

    Parámetros:
        surf: superficie pygame donde dibujar.
        x, y: centro de la estrella en píxeles.
        radio: tamaño de la estrella en píxeles.
        color: color en formato #RRGGBB.
    """
    pygame.draw.polygon(surf, _color(color),
                        [(x, y - radio), (x + radio // 3, y - radio // 3),
                         (x + radio, y), (x + radio // 3, y + radio // 3),
                         (x, y + radio), (x - radio // 3, y + radio // 3),
                         (x - radio, y), (x - radio // 3, y - radio // 3)])
    pygame.draw.circle(surf, _color(BLANCO), (x, y), max(2, radio // 4))


def dibujar_reticula(surf, cx, cy, hundimiento, y0=620, y1=1560):
    """Dibuja la retícula del espacio-tiempo, plana o hundida por el Sol.

    Parámetros:
        surf: superficie pygame donde dibujar.
        cx, cy: centro del hundimiento (posición del Sol) en píxeles.
        hundimiento: profundidad del hundimiento en píxeles (0 = plana).
            Es una exageración visual y se advierte en pantalla.
        y0, y1: límites verticales de la retícula en píxeles.
    """
    color = _color(LILA)
    sigma = 300.0
    # Líneas horizontales: se hunden en forma de campana cerca del Sol.
    for yy in range(y0, y1 + 1, 110):
        puntos = []
        for x in range(60, ANCHO - 60 + 1, 12):
            dy = hundimiento * math.exp(-((x - cx) / sigma) ** 2)
            dy *= max(0.0, 1.0 - abs(yy - cy) / 900.0)
            puntos.append((x, int(yy + dy)))
        pygame.draw.lines(surf, color, False, puntos, 3)
    # Líneas verticales: se cierran hacia el Sol al pasar cerca de él.
    for xx in range(120, ANCHO - 120 + 1, 120):
        puntos = []
        for y in range(y0, y1 + 1, 12):
            dx = hundimiento * 0.35 * math.exp(-((y - cy) / sigma) ** 2)
            dx *= 1 if xx < cx else -1
            puntos.append((int(xx + dx), y))
        pygame.draw.lines(surf, color, False, puntos, 3)


def curva_suave(puntos, muestras_por_tramo=16):
    """Devuelve puntos muestreados de una spline Catmull-Rom.

    Parametros:
        puntos: lista de puntos de paso (x, y); la curva pasa por todos.
        muestras_por_tramo: puntos muestreados entre cada par de pasos.
    Devuelve:
        Lista de puntos (x, y) sobre la curva suave.
    """
    if len(puntos) < 2:
        return list(puntos)
    extendidos = [puntos[0]] + list(puntos) + [puntos[-1]]
    salida = []
    for i in range(len(extendidos) - 3):
        p0, p1, p2, p3 = extendidos[i:i + 4]
        for j in range(muestras_por_tramo):
            s = j / muestras_por_tramo
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * s
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * s ** 2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * s ** 3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * s
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * s ** 2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * s ** 3)
            salida.append((int(x), int(y)))
    salida.append(puntos[-1])
    return salida



def dibujar_tierra(surf, cx, cy, radio=55):
    """Dibuja la Tierra como un disco azul con un casquete verde.

    Parámetros:
        surf: superficie pygame donde dibujar.
        cx, cy: centro de la Tierra en píxeles.
        radio: radio del disco en píxeles.
    """
    pygame.draw.circle(surf, _color(AZUL_OSCURO), (cx, cy), radio)
    pygame.draw.circle(surf, _color(VERDE_TIERRA),
                       (cx - radio // 4, cy - radio // 4), radio // 2)
    pygame.draw.circle(surf, _color(BLANCO), (cx, cy), radio, 3)


def dibujar_rayo_curvo(surf, puntos, color, grosor=7):
    """Dibuja un rayo de luz como una polilínea con un punto brillante.

    Parámetros:
        surf: superficie pygame donde dibujar.
        puntos: lista de (x, y) que recorre el rayo.
        color: color en formato #RRGGBB.
        grosor: grosor de la línea en píxeles.
    """
    if len(puntos) > 1:
        pygame.draw.lines(surf, _color(color), False, puntos, grosor)
    x, y = puntos[-1]
    pygame.draw.circle(surf, _color(color), (int(x), int(y)), 12)
    pygame.draw.circle(surf, _color(BLANCO), (int(x), int(y)), 4)


def dibujar_linea_punteada(surf, p0, p1, color, grosor=5, largo_guion=18,
                           largo_hueco=12):
    """Dibuja una línea recta punteada entre dos puntos.

    Parámetros:
        surf: superficie pygame donde dibujar.
        p0, p1: extremos de la línea (x, y) en píxeles.
        color: color en formato #RRGGBB.
        grosor: grosor de la línea en píxeles.
        largo_guion: longitud de cada guion en píxeles.
        largo_hueco: longitud de cada hueco entre guiones en píxeles.
    """
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    longitud = math.hypot(dx, dy)
    if longitud == 0:
        return
    ux, uy = dx / longitud, dy / longitud
    recorrido = 0.0
    while recorrido < longitud:
        fin = min(recorrido + largo_guion, longitud)
        x0 = p0[0] + ux * recorrido
        y0 = p0[1] + uy * recorrido
        x1 = p0[0] + ux * fin
        y1 = p0[1] + uy * fin
        pygame.draw.line(surf, _color(color), (x0, y0), (x1, y1), grosor)
        recorrido = fin + largo_hueco


def bezier(p0, p1, p2, n=40):
    """Devuelve n puntos de una curva de Bézier cuadrática.

    Parámetros:
        p0, p1, p2: puntos de control (x, y); p1 tira de la curva.
        n: número de puntos a muestrear.
    Devuelve:
        Lista de n puntos (x, y) sobre la curva.
    """
    puntos = []
    for i in range(n):
        t = i / (n - 1)
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        puntos.append((int(x), int(y)))
    return puntos


def dibujar_periodico(surf, x, y, ancho, alto, nombre, fecha, titulares):
    """Dibuja un periódico histórico recreado sobre papel pergamino.

    Parámetros:
        surf: superficie pygame donde dibujar.
        x, y: esquina superior izquierda de la tarjeta.
        ancho, alto: tamaño de la tarjeta en píxeles.
        nombre: nombre del periódico (p. ej. "The Times").
        fecha: fecha de la edición (en español).
        titulares: lista de titulares (citas históricas, en inglés).
    Devuelve:
        Coordenada y justo debajo de la tarjeta.
    """
    pygame.draw.rect(surf, _color(PERGAMINO), (x, y, ancho, alto))
    pygame.draw.rect(surf, _color(TINTA), (x, y, ancho, alto), 4)
    pygame.draw.rect(surf, _color(TINTA), (x + 12, y + 12, ancho - 24, alto - 24), 2)
    yy = y + 28
    yy = dibujar_texto(surf, nombre, 54, TINTA, x + ancho // 2, yy, ancho - 60, 1.1)
    yy = dibujar_texto(surf, fecha, 34, TINTA, x + ancho // 2, yy + 6, ancho - 60, 1.2)
    pygame.draw.line(surf, _color(TINTA), (x + 40, yy + 10), (x + ancho - 40, yy + 10), 3)
    yy += 26
    for titular in titulares:
        yy = dibujar_texto(surf, titular, 46, TINTA, x + ancho // 2, yy, ancho - 70, 1.15)
        yy += 8
    return y + alto

# --- Escenas: cada una recibe (surf, t_local, t_global) y dibuja un fotograma.

def escena_titulo(surf, t, tg):
    """Portada: la luz no tiene masa y, aun así, la gravedad la desvía.

    Parámetros:
        surf: superficie pygame donde dibujar.
        t: tiempo local de la escena en segundos.
        tg: tiempo global del vídeo en segundos.
    """
    surf.fill(_color(FONDO))
    cabecera(surf)
    yy = dibujar_texto(surf, "LA LUZ NO TIENE MASA.", 76, BLANCO,
                       ANCHO // 2, 200, 960, 1.1)
    dibujar_texto(surf, "¿POR QUÉ LA GRAVEDAD\nLA DESVÍA?", 72, DORADO,
                  ANCHO // 2, yy + 30, 960, 1.1)
    dibujar_reticula(surf, ANCHO // 2, 1100, 0, y0=680, y1=1500)
    # Un punto de luz azul cae en línea recta por la retícula plana.
    y_punto = 700 + (t / 4.0) * 760
    pygame.draw.line(surf, _color(AZUL), (ANCHO // 2, 700),
                     (ANCHO // 2, int(y_punto)), 6)
    dibujar_brillo(surf, ANCHO // 2, int(y_punto), 60, AZUL, 90)
    pygame.draw.circle(surf, _color(AZUL), (ANCHO // 2, int(y_punto)), 18)
    pygame.draw.circle(surf, _color(BLANCO), (ANCHO // 2, int(y_punto)), 6)
    pie(surf, "Sin masa… y aun así se dobla.")


def escena_sol_curvo(surf, t, tg):
    """El Sol en el centro hunde la retícula y desvía los rayos.

    Parámetros:
        surf: superficie pygame donde dibujar.
        t: tiempo local de la escena en segundos.
        tg: tiempo global del vídeo en segundos.
    """
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "EL SOL CURVA EL ESPACIO\nY EL TIEMPO", 76, BLANCO,
                  ANCHO // 2, 160, 960, 1.1)
    # El hundimiento crece durante la escena (curvatura exagerada).
    hundimiento = 150.0 * min(1.0, t / 2.5)
    dibujar_reticula(surf, ANCHO // 2, 950, hundimiento, y0=620, y1=1560)
    dibujar_sol(surf, ANCHO // 2, 950, 165)
    dibujar_texto(surf, "SOL", 44, AMARILLO, ANCHO // 2, 700, 400, 1.1)
    # Dos rayos que vienen de arriba se curvan hacia la Tierra.
    # Dos rayos que vienen de arriba rodean el Sol y llegan a la Tierra.
    rayo_izq = [(180, 640), (320, 740), (370, 990), (480, 1180),
                (680, 1300), (830, 1420)]
    rayo_der = [(900, 640), (780, 760), (730, 950), (760, 1150),
                (800, 1300), (830, 1420)]
    dibujar_rayo_curvo(surf, curva_suave(rayo_izq), AZUL, 7)
    dibujar_rayo_curvo(surf, curva_suave(rayo_der), AZUL, 7)
    dibujar_tierra(surf, 830, 1460, 55)
    dibujar_texto(surf, "TIERRA", 40, BLANCO, 830, 1530, 300, 1.1)
    dibujar_texto(surf, "curvatura exagerada", 36, DORADO, 300, 1560, 480, 1.1)
    pie(surf, "La luz sigue recta…\npor un espacio que ya no es recto.")


def escena_eclipse(surf, t, tg):
    """La Luna cruza el Sol: 29 de mayo de 1919, eclipse total.

    Parámetros:
        surf: superficie pygame donde dibujar.
        t: tiempo local de la escena en segundos.
        tg: tiempo global del vídeo en segundos.
    """
    surf.fill(_color(FONDO))
    cabecera(surf)
    yy = dibujar_texto(surf, "29 DE MAYO DE 1919", 76, DORADO, ANCHO // 2, 170, 960, 1.1)
    dibujar_texto(surf, "DURANTE UN ECLIPSE TOTAL", 54, BLANCO, ANCHO // 2, yy + 20, 960, 1.2)
    # La Luna entra por la izquierda y tapa el Sol al final de la escena.
    progreso = min(1.0, t / 5.0)
    x_luna = int(-260 + progreso * (ANCHO // 2 + 260))
    dibujar_sol(surf, ANCHO // 2, 850, 235)
    # Las estrellas aparecen a medida que la Luna tapa el Sol.
    import random
    azar = random.Random(1919)
    for _ in range(26):
        ex = azar.randint(70, ANCHO - 70)
        ey = azar.randint(480, 1450)
        if math.hypot(ex - ANCHO // 2, ey - 850) > 300:
            alfa = min(255, int(255 * progreso * 1.4))
            capa = pygame.Surface((30, 30), pygame.SRCALPHA)
            pygame.draw.circle(capa, (255, 255, 255, alfa), (15, 15), 4)
            surf.blit(capa, (ex - 15, ey - 15))
    dibujar_luna(surf, x_luna, 850, 228, con_corona=(progreso >= 1.0))
    dibujar_texto(surf, "LUNA", 40, SUAVE, x_luna, 1100, 300, 1.1)
    pie(surf, "La Luna tapa el Sol…\ny aparecen las estrellas de al lado.")


def geometria_estrellas():
    """Devuelve la geometría corregida del diagrama de las estrellas.

    Física que fija el dibujo: el rayo sale de la posición VERDADERA de
    la estrella, se curva hacia el Sol al rozar su limbo y llega a la
    Tierra; la posición APARENTE es la que se obtiene prolongando hacia
    atrás, en línea recta, el tramo final del rayo, y queda MÁS ALEJADA
    del Sol que la verdadera (la gravedad desplaza la imagen aparente
    hacia afuera del Sol, no hacia adentro). Por eso la aparente se ve
    también más separada del Sol que la verdadera desde la Tierra.

    Devuelve:
        Dict con el centro y el radio del Sol eclipsado, la posición
        verdadera (círculo rojo), la posición aparente (estrella
        dorada), la Tierra, el codo donde el tramo curvo se vuelve
        recto, los puntos del rayo (curvo hasta el codo y recto desde
        ahí hasta la Tierra) y el extremo de la prolongación punteada
        hacia atrás del tramo final, que pasa por la aparente.
    """
    centro_sol = (ANCHO // 2, 700)
    radio_sol = 190
    # Posición verdadera: junto al limbo del Sol (a 288 px de su centro).
    verdadera = (270, 600)
    # La Tierra, abajo a la derecha; el rayo termina en su borde superior.
    tierra = (830, 1460)
    llegada = (830, 1420)
    # Codo: fin del tramo curvo e inicio del tramo final recto.
    codo = (540, 1050)
    # Tramo curvo: de la verdadera al codo, rozando el limbo sin cruzarlo
    # (los puntos de paso quedan a 205 px o más del centro del Sol).
    curva = curva_suave([verdadera, (360, 800), (430, 900), codo])
    # Tramo final recto: del codo a la Tierra, sin curvar (así su
    # prolongación hacia atrás es una única recta bien definida).
    recto = []
    for i in range(13):
        s = i / 12.0
        recto.append((int(codo[0] + (llegada[0] - codo[0]) * s),
                      int(codo[1] + (llegada[1] - codo[1]) * s)))
    puntos_rayo = curva + recto[1:]
    # Dirección unitaria del tramo final (del codo a la Tierra).
    dx, dy = llegada[0] - codo[0], llegada[1] - codo[1]
    norma = math.hypot(dx, dy)
    ux, uy = dx / norma, dy / norma
    # Posición aparente: sobre la prolongación recta del tramo final
    # hacia atrás, a 600 px del codo; queda a 390 px del centro del Sol,
    # más lejos que la verdadera (288 px).
    aparente = (int(codo[0] - 600 * ux), int(codo[1] - 600 * uy))
    # La prolongación punteada sigue un poco más allá de la aparente.
    fin_prolongacion = (int(codo[0] - 670 * ux), int(codo[1] - 670 * uy))
    return {
        "centro_sol": centro_sol,
        "radio_sol": radio_sol,
        "verdadera": verdadera,
        "aparente": aparente,
        "tierra": tierra,
        "llegada": llegada,
        "codo": codo,
        "puntos_rayo": puntos_rayo,
        "fin_prolongacion": fin_prolongacion,
    }


def dibujar_leyenda_estrellas(surf):
    """Dibuja la leyenda de la escena de las estrellas, con su marca.

    Parámetros:
        surf: superficie pygame donde dibujar.
    Devuelve:
        None.
    """
    # Cada rótulo lleva a su izquierda la misma marca que en el diagrama:
    # anillo rojo para la posición verdadera, estrella dorada para la
    # aparente. La marca se coloca midiendo el ancho real del texto.
    fuente = cargar_fuente(36)
    for texto, color, y, es_verdadera in [
            ("DONDE DEBERÍAN ESTAR", ROJO, 1150, True),
            ("DONDE SE VIERON", AMARILLO, 1240, False)]:
        x_centro = 360
        ancho = fuente.size(texto)[0]
        x_marca = x_centro - ancho // 2 - 44
        y_marca = y + 18
        if es_verdadera:
            pygame.draw.circle(surf, _color(ROJO), (x_marca, y_marca), 15, 4)
        else:
            dibujar_estrella(surf, x_marca, y_marca, 18, AMARILLO)
        dibujar_texto(surf, texto, 36, color, x_centro, y, 700, 1.2)


def escena_estrellas(surf, t, tg):
    """Eclipse total: las estrellas junto al Sol se ven fuera de lugar.

    El rayo sale de la posición verdadera (círculo rojo, junto al
    limbo), roza el Sol y llega a la Tierra; la estrella dorada marca
    la posición aparente, sobre la prolongación punteada del tramo
    final, más alejada del Sol que la verdadera.

    Parámetros:
        surf: superficie pygame donde dibujar.
        t: tiempo local de la escena en segundos.
        tg: tiempo global del vídeo en segundos.
    """
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "LAS ESTRELLAS ESTABAN\nFUERA DE LUGAR", 72, BLANCO,
                  ANCHO // 2, 150, 960, 1.1)
    geo = geometria_estrellas()
    # Sol eclipsado con corona, arriba; campo de estrellas alrededor.
    dibujar_luna(surf, ANCHO // 2, 700, 190, con_corona=True)
    import random
    azar = random.Random(29)
    for _ in range(30):
        ex = azar.randint(70, ANCHO - 70)
        ey = azar.randint(420, 1400)
        if math.hypot(ex - ANCHO // 2, ey - 700) > 260 and not (100 < ex < 620 and 1100 < ey < 1300):
            # Sin estrellas de fondo encima de las dos protagonistas.
            if (math.hypot(ex - geo["verdadera"][0], ey - geo["verdadera"][1]) > 70
                    and math.hypot(ex - geo["aparente"][0], ey - geo["aparente"][1]) > 70):
                dibujar_estrella(surf, ex, ey, azar.randint(5, 9), SUAVE)
    # Prolongación punteada del tramo final hacia atrás: la recta que el
    # observador prolonga con la vista y en cuyo extremo está la aparente.
    dibujar_linea_punteada(surf, geo["codo"], geo["fin_prolongacion"],
                           AMARILLO, 5)
    # El rayo sale de la verdadera, roza el Sol y llega a la Tierra.
    dibujar_rayo_curvo(surf, geo["puntos_rayo"], AMARILLO, 7)
    # La verdadera es un anillo rojo hueco; la aparente, una estrella
    # dorada sobre la prolongación punteada.
    pygame.draw.circle(surf, _color(ROJO), geo["verdadera"], 26, 4)
    dibujar_estrella(surf, geo["aparente"][0], geo["aparente"][1], 26,
                     AMARILLO)
    dibujar_tierra(surf, 830, 1460, 55)
    dibujar_texto(surf, "TIERRA", 40, BLANCO, 830, 1530, 300, 1.1)
    dibujar_leyenda_estrellas(surf)
    pie(surf, "Su luz roza el Sol y llega torcida.")

def escena_numeros(surf, t, tg):
    """Los números: 1,75″ de Einstein frente a 0,87″ de Newton, y las medidas.

    Parámetros:
        surf: superficie pygame donde dibujar.
        t: tiempo local de la escena en segundos.
        tg: tiempo global del vídeo en segundos.
    """
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "EINSTEIN DECÍA: 1,75″", 64, DORADO, ANCHO // 2, 200, 960, 1.1)
    dibujar_texto(surf, "NEWTON DECÍA: 0,87″", 64, BLANCO, ANCHO // 2, 320, 960, 1.1)
    # Caja con la fórmula de la relatividad general.
    pygame.draw.rect(surf, _color(VINO), (70, 480, ANCHO - 140, 170))
    pygame.draw.rect(surf, _color(DORADO), (70, 480, ANCHO - 140, 170), 4)
    dibujar_texto(surf, "Desviación = 4 · G · M / (c² · R)", 44, BLANCO,
                  ANCHO // 2, 520, ANCHO - 200, 1.2)
    dibujar_texto(surf, "El Sol desvía la luz el doble\nde lo que predice Newton.",
                  46, BLANCO, ANCHO // 2, 700, 960, 1.3)
    # Barras comparativas: Einstein el doble de larga que Newton.
    dibujar_texto(surf, "EINSTEIN  1,75″", 44, DORADO, 300, 950, 500, 1.1)
    pygame.draw.rect(surf, _color(DORADO), (90, 1010, 700, 42))
    dibujar_texto(surf, "NEWTON  0,87″", 44, BLANCO, 280, 1080, 500, 1.1)
    pygame.draw.rect(surf, _color(BLANCO), (90, 1140, 350, 42))
    # Medidas de las dos expediciones de 1919.
    dibujar_texto(surf, "SOBRAL · 1,98″ ± 0,12″", 52, AMARILLO,
                  ANCHO // 2, 1260, 960, 1.2)
    dibujar_texto(surf, "PRÍNCIPE · 1,61″ ± 0,30″", 52, AMARILLO,
                  ANCHO // 2, 1350, 960, 1.2)
    pie(surf, "Medido en 1919, en dos continentes.")


def escena_geodesica(surf, t, tg):
    """Nunca es una atracción: la luz sigue una geodésica.

    Parámetros:
        surf: superficie pygame donde dibujar.
        t: tiempo local de la escena en segundos.
        tg: tiempo global del vídeo en segundos.
    """
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "NUNCA ES UNA\nATRACCIÓN", 92, DORADO, ANCHO // 2, 180, 960, 1.1)
    # Retícula hundida con un rayo que la sigue (geodésica) y una regla recta.
    hundimiento = 130.0
    dibujar_reticula(surf, ANCHO // 2, 1080, hundimiento, y0=640, y1=1500)
    dibujar_sol(surf, ANCHO // 2, 1080, 120)
    # Regla recta (punteada): lo que sería recto sin gravedad.
    for x in range(120, 961, 40):
        pygame.draw.line(surf, _color(GRIS), (x, 1080), (x + 20, 1080), 5)
    dibujar_texto(surf, "REGLA RECTA", 36, GRIS, 250, 1020, 400, 1.1)
    # Geodésica: el rayo sigue el hundimiento del espacio.
    puntos = []
    for x in range(120, 961, 10):
        y = 1080 + hundimiento * math.exp(-((x - ANCHO // 2) / 300.0) ** 2)
        puntos.append((x, int(y)))
    dibujar_rayo_curvo(surf, puntos, AMARILLO, 7)
    dibujar_texto(surf, "GEODÉSICA", 40, AMARILLO, ANCHO // 2, 1330, 500, 1.1)
    pie(surf, "La luz no siente ninguna fuerza.\nSigue la línea más recta posible: una geodésica.")


def escena_periodicos(surf, t, tg):
    """La prensa de noviembre de 1919: Einstein, famoso de la noche a la mañana.

    Parámetros:
        surf: superficie pygame donde dibujar.
        t: tiempo local de la escena en segundos.
        tg: tiempo global del vídeo en segundos.
    """
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "LA PRENSA, AL DÍA SIGUIENTE", 48, DORADO,
                  ANCHO // 2, 150, 960, 1.2)
    dibujar_periodico(surf, 60, 260, ANCHO - 120, 560, "The Times",
                      "7 de noviembre de 1919 · Londres",
                      ["REVOLUTION IN SCIENCE.",
                       "NEW THEORY OF THE UNIVERSE.",
                       "NEWTONIAN IDEAS OVERTHROWN."])
    dibujar_periodico(surf, 60, 880, ANCHO - 120, 480, "New York Times",
                      "10 de noviembre de 1919",
                      ["LIGHTS ALL ASKEW IN THE HEAVENS",
                       "EINSTEIN THEORY TRIUMPHS"])
    pie(surf, "FAMOSO DE LA NOCHE A LA MAÑANA\nEl 6 de noviembre de 1919 se anunció el resultado en Londres.")


def escena_cierre(surf, t, tg):
    """Cierre: la luz no tiene masa, pero el espacio sí se dobla.

    Parámetros:
        surf: superficie pygame donde dibujar.
        t: tiempo local de la escena en segundos.
        tg: tiempo global del vídeo en segundos.
    """
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_sol(surf, ANCHO // 2, 700, 150)
    dibujar_luna(surf, ANCHO // 2, 700, 145, con_corona=True)
    yy = dibujar_texto(surf, "LA LUZ NO TIENE MASA.", 76, BLANCO,
                       ANCHO // 2, 980, 960, 1.1)
    yy = dibujar_texto(surf, "PERO EL ESPACIO SÍ SE DOBLA.", 60, DORADO,
                       ANCHO // 2, yy + 20, 960, 1.1)
    dibujar_texto(surf, "1,75″ frente a 0,87″:\nEinstein tenía razón.", 56, BLANCO,
                  ANCHO // 2, yy + 40, 960, 1.3)
    dibujar_texto(surf, "REOX LAB · Ciencia y tecnología sin humo", 36, DORADO,
                  ANCHO // 2, 1780, 960, 1.2)


def escena_suscripcion(surf, t, tg):
    """Tarjeta de suscripción: solo al final del vídeo.

    Parámetros:
        surf: superficie pygame donde dibujar.
        t: tiempo local de la escena en segundos.
        tg: tiempo global del vídeo en segundos.
    """
    surf.fill(_color(VINO))
    dibujar_luna(surf, ANCHO // 2, 480, 120, con_corona=True)
    dibujar_texto(surf, "SUSCRÍBETE", 110, BLANCO, ANCHO // 2, 760, 960, 1.1)
    dibujar_texto(surf, "@reoxlab", 84, DORADO, ANCHO // 2, 960, 960, 1.1)
    pygame.draw.line(surf, _color(DORADO), (240, 1160), (ANCHO - 240, 1160), 4)
    dibujar_texto(surf, "Ciencia y tecnología sin humo", 44, BLANCO,
                  ANCHO // 2, 1220, 960, 1.2)



# Escenas en orden: (nombre, duración en segundos, función).
ESCENAS = [
    ("titulo", 4, escena_titulo),
    ("sol-curvo", 5, escena_sol_curvo),
    ("eclipse", 6, escena_eclipse),
    ("estrellas", 6, escena_estrellas),
    ("numeros", 6, escena_numeros),
    ("geodesica", 5, escena_geodesica),
    ("periodicos", 5, escena_periodicos),
    ("cierre", 4, escena_cierre),
    ("suscripcion", 3, escena_suscripcion),
]

DURACION = sum(d for _, d, _ in ESCENAS)


def fotograma_en(tiempo_s):
    """Devuelve la superficie pygame del fotograma en un instante dado.

    Parámetros:
        tiempo_s: instante del vídeo en segundos (0 <= t < DURACION).
    Devuelve:
        pygame.Surface de 1080×1920 con ese fotograma.
    """
    pygame.init()
    pygame.font.init()
    surf = pygame.Surface((ANCHO, ALTO))
    acumulado = 0.0
    for _, duracion, funcion in ESCENAS:
        if tiempo_s < acumulado + duracion:
            funcion(surf, tiempo_s - acumulado, tiempo_s)
            return surf
        acumulado += duracion
    # Si t cae justo en el final, se usa el último fotograma.
    _, _, funcion = ESCENAS[-1]
    funcion(surf, ESCENAS[-1][1], DURACION)
    return surf


def extraer_fotogramas(segundos, carpeta):
    """Guarda en PNG los fotogramas de los instantes pedidos.

    Parámetros:
        segundos: lista de instantes en segundos.
        carpeta: directorio donde guardar los PNG.
    Devuelve:
        Lista con las rutas de los PNG guardados.
    """
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = []
    for s in segundos:
        surf = fotograma_en(float(s))
        ruta = carpeta / f"frame-{float(s):05.1f}s.png"
        pygame.image.save(surf, str(ruta))
        rutas.append(ruta)
    return rutas


def renderizar_video(salida):
    """Renderiza el vídeo completo y lo codifica en MP4 con ffmpeg.

    Parámetros:
        salida: ruta del MP4 de salida (1080×1920, 30 fps, sin audio).
    Devuelve:
        Número de fotogramas escritos.
    """
    import imageio
    import imageio_ffmpeg
    print(f"ffmpeg: {imageio_ffmpeg.get_ffmpeg_exe()}")
    escritor = imageio.get_writer(
        str(salida), fps=FPS, codec="libx264", quality=8,
        pixelformat="yuv420p", macro_block_size=8, ffmpeg_log_level="error")
    n_frames = int(DURACION * FPS)
    for i in range(n_frames):
        surf = fotograma_en(i / FPS)
        rgb = pygame.image.tostring(surf, "RGB")
        arr = np.frombuffer(rgb, dtype=np.uint8).reshape(ALTO, ANCHO, 3)
        escritor.append_data(arr)
        if (i + 1) % 150 == 0:
            print(f"  {i + 1}/{n_frames} fotogramas")
    escritor.close()
    return n_frames


def main():
    """Punto de entrada: renderiza el vídeo o extrae fotogramas.

    Parámetros (línea de comandos):
        --salida: ruta del MP4 (por defecto, eclipse-1919-9x16.mp4).
        --fotogramas: instantes en segundos, separados por comas, para
            guardar PNG en vez de renderizar el vídeo.
        --carpeta-frames: carpeta de los PNG (por defecto, frames).
    """
    parser = argparse.ArgumentParser(description="Renderiza el vídeo Eclipse 1919.")
    parser.add_argument("--salida", default="eclipse-1919-9x16.mp4")
    parser.add_argument("--fotogramas", default="")
    parser.add_argument("--carpeta-frames", default="frames")
    args = parser.parse_args()
    if args.fotogramas:
        segundos = [float(x) for x in args.fotogramas.split(",") if x.strip()]
        rutas = extraer_fotogramas(segundos, args.carpeta_frames)
        for ruta in rutas:
            print(f"guardado {ruta}")
    else:
        n = renderizar_video(args.salida)
        print(f"vídeo guardado: {args.salida} ({n} fotogramas, {DURACION} s)")


if __name__ == "__main__":
    main()
