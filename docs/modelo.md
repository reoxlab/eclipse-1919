# Modelo físico: el eclipse de 1919 y la desviación de la luz

## La predicción

La relatividad general predice que un rayo de luz que pasa cerca de una
masa M a una distancia de máximo acercamiento b se desvía un ángulo

    θ = 4 · G · M / (c² · b)

donde G es la constante de gravitación, c la velocidad de la luz y b el
parámetro de impacto. La deducción sale de la ecuación de la geodésica
nula en la métrica de Schwarzschild; en aproximación de campo débil la
mitad del efecto viene de la parte temporal de la métrica (lo que ya da
el principio de equivalencia) y la otra mitad de la parte espacial: la
luz, que se mueve por el espacio tan rápido como por el tiempo, siente
las dos por igual. Un cuerpo lento solo siente la primera.

La predicción newtoniana (tratar la luz como partículas con masa que
caen en el campo gravitatorio, o aplicar solo el principio de
equivalencia) da exactamente la mitad:

    θ_newton = 2 · G · M / (c² · b)

## Los números (verificados 2026-12-03)

Constantes usadas (CODATA 2018 / IAU 2015, valores nominales):

| Símbolo | Valor | Unidad |
|---|---|---|
| G | 6,67430 × 10⁻¹¹ | m³ kg⁻¹ s⁻² |
| M☉ | 1,98847 × 10³⁰ | kg |
| R☉ | 6,9634 × 10⁸ | m |
| c | 299 792 458 (exacto) | m/s |

Para un rayo que roza el limbo solar (b = R☉):

| Predicción | Valor |
|---|---|
| Relatividad general | 1,75″ (1,7496″ con estas constantes; 1,7512″ con astropy) |
| Newton | 0,87″ (0,8748″) |
| Cociente RG / Newton | 2,0 |

El cálculo está en `src/eclipse_1919/fisica.py` y cubierto por tests
(`tests/test_fisica.py`): el valor de RG sale 1,75″ ± 0,01″ y el de
Newton 0,87″ ± 0,01″.

## Lo que se midió en 1919

El 29 de mayo de 1919 hubo un eclipse total de Sol con un campo rico de
estrellas brillantes alrededor del Sol. Dos expediciones británicas,
organizadas por el Comité Permanente Conjunto de Eclipses bajo la
superintendencia del Astrónomo Real Frank Dyson, fotografiaron las
estrellas junto al Sol eclipsado y compararon sus posiciones con las
mismas estrellas fotografiadas de noche, meses después:

| Estación | Equipo | Medida (reducida al limbo solar) |
|---|---|---|
| Sobral, Brasil | Andrew Crommelin (equipo de Dyson) | **1,98″ ± 0,12″** |
| Príncipe, África | Arthur Eddington | **1,61″ ± 0,30″** |

Resultados anunciados el 6 de noviembre de 1919 en la reunión conjunta
de la Royal Society y la Royal Astronomical Society, y publicados en
Dyson, Eddington y Davidson, *Philosophical Transactions of the Royal
Society* A 220 (1920), 291–333.

Lectura: Sobral está un 13 % por encima de 1,75″ y Príncipe un 8 % por
debajo; ambas medidas son compatibles con Einstein (1,75″) dentro de
sus errores y claramente incompatibles con Newton (0,87″). El astrografo
de Sobral dio además 0,93″, cerca del valor newtoniano, pero había
perdido el enfoque durante el eclipse y Dyson lo descartó del resultado
final; la decisión consta en el artículo de 1920 y en la literatura
posterior (Kennefick, 2009). El vídeo no entra en esa polémica: muestra
los dos valores aceptados.

Medidas posteriores: el equipo del Observatorio Lick en el eclipse de
1922 midió 1,72″ ± 0,11″. Las medidas modernas por radioastronomía
(VLBI) confirman 1,75″ con precisión de centésimas de punto porcentual.

## Fuentes

1. Dyson, F. W., Eddington, A. S. y Davidson, C. (1920). «A determination
   of the deflection of light by the Sun's gravitational field, from
   observations made at the total eclipse of May 29, 1919».
   *Philosophical Transactions of the Royal Society of London*, A 220,
   291–333.
2. Eddington, A. S. (1920). *Space, Time and Gravitation*. Cambridge
   University Press, cap. VII (tabla Sobral 1,98″ ± 0,12″;
   Príncipe 1,61″ ± 0,30″).
3. Kennefick, D. (2019). «The 1919 measurement of the deflection of
   light». arXiv:1409.7812 — revisión de la expedición y sus medidas.
4. Physics Today (2019). «The significance of the 1919 total solar
   eclipse» — Sobral 1,98″ ± 0,12″, Príncipe 1,61″ ± 0,3″; Lick 1922:
   1,72″ ± 0,11″.
5. Cálculo de 1,75″ a partir de θ = 4GM/(c²R): verificación con astropy,
   1,75119″ (galaxiesbook.org, cap. 15, «Gravitational lensing»).
6. Titulares: *The Times*, Londres, 7 de noviembre de 1919,
   «REVOLUTION IN SCIENCE. NEW THEORY OF THE UNIVERSE. NEWTONIAN IDEAS
   OVERTHROWN.»; *New York Times*, 10 de noviembre de 1919,
   «LIGHTS ALL ASKEW IN THE HEAVENS / EINSTEIN THEORY TRIUMPHS».
   Se citan en inglés solo como documento histórico.

## Supuestos y límites

- La fórmula θ = 4GM/(c²b) es la aproximación de campo débil y primer
  orden. Para el Sol, GM/(c²R) ≈ 2 × 10⁻⁶, así que los términos de
  orden superior son despreciables (menos de una milésima de segundo
  de arco).
- La desviación cae como 1/b: una estrella al doble de distancia del
  centro del Sol se desvía la mitad. Los valores de 1919 están
  «reducidos al limbo solar», es decir, extrapolados a b = R☉.
- La curvatura que se ve en la animación está MUY exagerada: la
  desviación real (1,75″) es invisible a simple vista, del orden del
  grosor de un lápiz visto a medio kilómetro. El vídeo lo advierte en
  pantalla («curvatura exagerada»), como el original.
- El dibujo del eclipse no está a escala: el Sol, la Luna y las
  distancias entre ellos son esquemáticos. La Luna tapa el Sol porque
  está mucho más cerca, no porque tenga su mismo tamaño.
- Las posiciones de las estrellas en la escena del eclipse son
  ilustrativas, no un mapa real del campo de la Hyades de 1919.
- Geometría del diagrama de las estrellas (corregida 2026-12-04): el
  rayo sale de la posición VERDADERA (círculo rojo, junto al limbo),
  roza el Sol y llega a la Tierra; la posición APARENTE (estrella
  dorada) está sobre la prolongación recta punteada del tramo final
  del rayo, más alejada del Sol que la verdadera, porque la gravedad
  desplaza la imagen aparente hacia afuera del Sol. La versión
  anterior del diagrama lo tenía al revés (el rayo salía de la
  aparente) y se corrigió con tests de geometría en
  `tests/test_video.py`.
- El vídeo no tiene narración (no había grabación de voz disponible);
  todo el contenido está en texto en pantalla, en español.
