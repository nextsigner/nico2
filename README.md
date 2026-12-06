# Nico2 · Carrera de autos

Juego QML (Qt 6) para [Runik](https://github.com/nextsigner/runik), clon de
[Nico](https://github.com/nextsigner/Nico) (carrera de caballos) con las mismas reglas,
pero con autos: de 10 autos, en cada carrera corren 5 elegidos al azar (en carriles
mezclados) en una pista circular de 5 carriles, a 10 vueltas. Gana uno al azar.

En Runik abrí `https://github.com/nextsigner/nico2`.

## Cómo se juega

1. En el celular, abajo aparece la dirección para apostar (ej. `192.168.1.40:8080`).
2. Cada jugador la abre en su navegador, pone su nombre, toca **Entrar** y apuesta
   (10, 20, 50, 100 o **Todo**) a uno de los 5 autos que corren.
3. Cuando apostaron todos los conectados, la carrera larga sola (cuenta 3, 2, 1 y disparo).
   Si no hay nadie conectado, se larga con **▶ Largar**.
4. Durante la carrera, arriba se ve en qué vuelta va el puntero y un cuadro abajo muestra
   las apuestas y en qué puesto va cada auto. Se anuncia cada vuelta y la **última vuelta**.
   La carrera dura unos 50 segundos: los últimos 2 segundos van en cámara lenta (0,4x) y la
   cámara se pone horizontal sobre la línea de llegada.
5. Al terminar aparece el orden de llegada y cuánto ganó o perdió cada uno.
   La cámara enfoca al auto ganador y el cuadro de resultados queda a la derecha.
   **Otra carrera (10)** arranca sola a los 10 segundos si nadie la toca.

Necesita Runik con servidor HTTP (`import runik.ServidorHttp`, ver HTTP.md en el repo de Runik).
Los jugadores tienen que estar en la misma red Wi-Fi que el celular.

### Torneo

- Cada jugador empieza con 100 fichas. Si su auto gana, cobra 5 veces lo apostado.
- Con 0 fichas aparece **"FULANO" PERDIÓ** y queda afuera: ya no hace falta su apuesta para largar.
- Si queda un solo jugador con fichas, ese gana sin llegar a 1000.
- El primero que llega a 1000 fichas: **"FULANO" GANÓ** y se muestra la tabla de posiciones
  con todos los jugadores en línea y sus fichas. La carrera siguiente empieza un torneo nuevo.

### Autos

1 Rojo, 2 Azul, 3 Verde, 4 Amarillo, 5 Negro, 6 Blanco, 7 Naranja, 8 Violeta, 9 Celeste, 10 Gris.
Cada uno lleva su número en las puertas y en el techo.

Hay gradas con público junto a la llegada, torres de luz, música de fondo (botón **♪ Música**,
4 temas originales, uno distinto en cada carrera) y ruido de motores durante la carrera.
El sonido sale por el Bluetooth o los auriculares si están conectados.

Si Runik tiene Qt Text to Speech, la cuenta, la largada, las vueltas, el ganador, quién perdió
y quién ganó el torneo se dicen en voz alta. Texto grande, en negrita, blanco sobre fondo negro.
Los botones funcionan con TalkBack.

## Cómo está hecho

- `Auto.qml`: el sedán (modelo 3D hecho con Meshy AI) en partes: carrocería (del color de
  cada auto), vidrios, faros, luces traseras y 4 ruedas que giran según lo que avanza.
  Las mallas están en `auto/*.mesh` (formato nativo de Qt Quick 3D, unos 98 mil triángulos
  por auto) y los carteles con los números en `auto/numero1..10.png`.
- `Carrera.qml`: la pista, la cámara (una sola vista en perspectiva desde adentro de la pista
  que sigue al grupo de adelante y se aleja si se estiran) y la lógica: cada auto cambia de
  velocidad al azar cada medio segundo a segundo y medio, y tiene un remate propio en la
  última vuelta y media. El avance se mide sobre el carril del medio, así que ningún carril
  tiene ventaja. Un regulador hace que el puntero llegue a los 47 s de carrera.
- `pista/`: la pista de asfalto (radios 740 a 1060), las líneas de los carriles, los pianos
  rojos y blancos, el muro, las gradas y el techo, generados con `herramientas/pista.py`
  (que también genera `gradas/publico.xml` y los carteles de los números).
- `web/index.html`: la página de apuestas. La sirve la propia app con
  `ServidorHttp` en el puerto 8080; la API es `GET /api/estado?nombre=…` y
  `POST /api/apostar` con `{nombre, auto, monto}`.
- `musica/*.ogg`: los mismos 4 temas originales de Nico, compuestos y sintetizados con
  `herramientas/musica_galope.py` y `herramientas/canciones.py`, sin derechos de terceros.
- `sonidos/motor.wav`: ruido de motores sintetizado con `herramientas/motor.py`.
- `herramientas/stl_auto.py`: el script que convierte el STL del auto en los `.mesh`
  (`python3 herramientas/stl_auto.py sedan.stl auto 0.45`).
