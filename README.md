# Eclipse 1919 — versión Reox Lab

Animación 2D (pygame, sin OpenFOAM: aquí no hay flujo que simular) del
reel de @physicsgene «Light has no mass. So why does gravity bend it?»
(Instagram DfdMfQKxWV8, 7 nov 2026).

## El vídeo

- `eclipse-1919-9x16.mp4` — 1080×1920, 44 s, 30 fps, sin audio.
- Misma estructura narrativa del original, con diseño Reox Lab y con
  los números que el original no da: la desviación de la relatividad
  general es de **1,75 segundos de arco** frente a los **0,87** de
  Newton, y las medidas de 1919: Sobral **1,98″ ± 0,12″** y Príncipe
  **1,61″ ± 0,30″**.
- Texto completo en español en pantalla, **sin narración**: no había
  grabación de voz disponible para este proyecto, así que todo el
  contenido va en texto (decisión documentada; el original sí tenía
  narración en inglés).

## Escenas

| Tiempo | Escena |
|---|---|
| 0–4 s | Portada: «La luz no tiene masa. ¿Por qué la gravedad la desvía?» |
| 4–9 s | El Sol curva el espacio y el tiempo; rayos desviados a la Tierra (curvatura exagerada) |
| 9–15 s | Eclipse: la Luna cruza el Sol, 29 de mayo de 1919 |
| 15–21 s | Eclipse total: las estrellas estaban fuera de lugar |
| 21–27 s | Los números: 1,75″ frente a 0,87″; Sobral y Príncipe |
| 27–32 s | Nunca es una atracción: la luz sigue una geodésica |
| 32–37 s | La prensa: The Times (7 nov 1919) y New York Times (10 nov 1919) |
| 37–41 s | Cierre: «La luz no tiene masa. Pero el espacio sí se dobla.» |
| 41–44 s | Tarjeta de suscripción: «Suscríbete», @reoxlab |

## Física

Ver `docs/modelo.md`. Resumen: la luz no tiene masa, así que ninguna
fuerza tira de ella; sigue la línea más recta posible (una geodésica)
por un espacio-tiempo que el Sol curva. Einstein predijo el doble de
desviación que Newton (1,75″ frente a 0,87″) y las dos expediciones de
1919, en Sobral (Brasil) y Príncipe (África), midieron valores
compatibles con Einstein.

## Uso

```bash
# Entorno (HAL): venv ~/eclipse-1919/venv (Python 3.14 + pygame)
~/eclipse-1919/venv/bin/python -m pytest tests/ -q
PYTHONPATH=src:render ~/eclipse-1919/venv/bin/python render/video_pygame.py
# Fotogramas de verificación (sin renderizar el vídeo):
PYTHONPATH=src:render ~/eclipse-1919/venv/bin/python render/video_pygame.py \
    --fotogramas "2,6,12,18,24,29,34,39" --carpeta-frames frames
```

## Estructura

```text
src/eclipse_1919/fisica.py   números (θ = 4GM/c²R) y textos en pantalla
render/video_pygame.py       animación 2D headless + ffmpeg (imageio)
tests/                       tests de física, texto y render
docs/modelo.md               física, números verificados con fuentes, supuestos
reel-DfdMfQKxWV8.json        datos del reel original (referencia)
```

## Desviaciones respecto al encargo

- **Sin símbolo θ en pantalla**: Montserrat no trae la theta griega
  (verificado en el mapa de glifos con fontTools). La ecuación se
  escribe con la palabra «Desviación = 4 · G · M / (c² · R)». Hay un
  test que comprueba que todos los caracteres en pantalla existen en
  Montserrat.
- **pygame compilado desde el código fuente**: no hay rueda de pygame
  para Python 3.14; se instalaron las librerías de desarrollo de SDL2
  por apt (`libsdl2-dev` y compañía) y pip compiló pygame 2.6.1.
- **Codificación con imageio-ffmpeg**: no hay ffmpeg en el PATH del
  sistema; `imageio-ffmpeg` trae su propio binario.

## Licencia y crédito

Inspirado en el reel de @physicsgene. Marca Reox Lab: vino #80001E,
dorado #CCA757, carbón #131315, Montserrat, «Ciencia y tecnología sin
humo». Todo en español y en sistema métrico; los titulares de 1919 se
citan en inglés solo como documento histórico.
