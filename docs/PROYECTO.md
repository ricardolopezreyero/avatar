<!-- RLR · Avatar — Ricardo López Reyero -->
# Avatar · Proyecto completo: un cuerpo que hace todo

Ricardo López Reyero · 30 de diciembre de 2026

Este documento es para trabajarlo en el repositorio `avatar`. Trae las decisiones, los 83 huesos con su lugar exacto, las 65 articulaciones con sus topes, la cara, la biblioteca de movimientos, los lotes de 1,000 avatares, el orden de trabajo con sus pruebas y, al final, las 2,500 acciones y las fuentes.

**De dónde sale cada número.** Ningún número va sin origen:

- **[1], [2]…** es una fuente, con su enlace en la sección 18.
- **M** está medido en nuestros propios archivos.
- **D** es decisión de diseño: no es un dato del cuerpo humano y se puede cambiar.

Va acompañado de `esqueleto.json` (los 83 huesos listos para que los lea el creador) y `esqueleto.png` (el dibujo con los lugares).

**Cómo usarlo:** guárdalo en el repositorio `avatar` como `docs/PROYECTO.md` y pega esto en una sesión nueva:

> Lee `CLAUDE.md` y `docs/PROYECTO.md` completos. Trabaja en la primera fase que no esté terminada, en una rama aparte. No pases a la siguiente fase hasta que su prueba salga bien, y enséñame fotos o video de cada avance. Si algo cuesta dinero, dime cuánto antes. Al terminar cada fase, márcala en el documento y escribe qué se midió.

## Contenido

1. La idea en una página
2. Cómo está hoy
3. El esqueleto: 83 huesos y dónde va cada uno
4. Las 65 articulaciones y hasta dónde doblan
5. La cara: 52 movimientos
6. Lo que hace que se vea vivo
7. La biblioteca de movimientos
8. Tres versiones de cada avatar
9. Ropa y pelo
10. Lotes de 1,000 avatares únicos
11. Qué se entrega a la isla
12. Las fases, en orden
13. El examen de 50 acciones
14. Reglas que no se rompen
15. Decisiones que le tocan a Ricardo
16. Qué necesita cada tema
17. Las 2,500 acciones
18. Fuentes

---

## 1. La idea en una página

**Los movimientos se hacen una sola vez, aquí, y todos los avatares los comparten.** No van dentro de cada avatar.

| Parte | Qué es | Dónde vive |
|---|---|---|
| El cuerpo | Cara, piel, pelo, ropa y huesos de cada persona | `avatar` |
| Los movimientos | Una biblioteca única para todos | `avatar` |
| El cuándo y dónde | La matriz: lugar, hora, objeto, clima, carácter | `isla` |

**Por qué:**

- **Peso.** Dentro de cada avatar habría 1,000 copias de lo mismo.
- **Correcciones.** Si un saludo queda mal, se arregla una vez y los 1,000 lo aprenden.
- **Futuro.** Un avatar nuevo nace sabiendo todo.

**La condición:** todos los avatares usan exactamente el mismo esqueleto, con los mismos nombres. Por eso el esqueleto se cierra antes de fabricar en serie. Cambiarlo después obliga a rehacer todos.

**2,500 acciones no son 2,500 animaciones.** Son unos 240 movimientos base, 40 formas de mano y 30 caras que se combinan. «Beber sentado, cansado y viendo el mar» es una postura, un brazo, una mano, una cara y una mirada al mismo tiempo.

## 2. Cómo está hoy

**El creador es propio.** El cuerpo se hace en Unreal Engine, con su licencia, y de ahí sale el archivo para la página.

| | Gente de la isla | V1 (`ella`) | V2 (la portada) |
|---|---|---|---|
| Huesos | 22 | 55 | **0 en el archivo final** |
| Dedos | No | Sí | No se mueven |
| Movimientos de cara | 6 | 6 | 0 |
| Animaciones guardadas | 2 | 2 | 0 |
| Triángulos (M) | 13,600 a 18,200 | 71,416 | por medir |
| Peso (M) | 0.79 MB en promedio, 1.03 la mayor | 6.0 MB | se baja aparte |
| Cómo se ve | Bien de lejos | Videojuego bueno | La mejor |

**El hallazgo más importante:** la V2 sí nace con huesos. Se pierden al final, porque `fabrica/web/junta.py` guarda forma, relieve y dibujo, pero no guarda el esqueleto ni las amarras de la piel. Hay que conservarlos, no inventarlos.

Hay tres cosas más que corregir ahí:

1. **Los brazos se bajan de forma permanente** (`posa`). Con esqueleto, el archivo guarda la postura original y los brazos bajan con una animación.
2. **Cada punto de la piel llega a tener hasta 12 huesos amarrados.** El three.js del repositorio usa 4 (M). Hay que quedarse con los 4 más fuertes y volver a sumar 100 %. Si no, la piel se deforma mal.
3. **La cara se exporta sin gestos** (`export_morph_targets=False` en `fabrica/unreal/formas.py`). En `candidatos/` ya hay un programa que saca 51 de los 52 gestos.

## 3. El esqueleto: 83 huesos y dónde va cada uno

**El número exacto: 83 huesos. 67 mueven el cuerpo y 16 evitan que la piel se tuerza como trapo.** La V1 ya tiene 55; le faltan 12 de movimiento y los 16 de torsión.

### Por qué 83, si una persona tiene 206

Un adulto tiene 206 huesos: 80 en cabeza y tronco y 126 en brazos y piernas [4]. Muchos no se mueven por separado, o no se notan por fuera. Aquí cada hueso digital representa a uno o varios reales, y no falta ninguno:

| Zona | Huesos reales [4] | Huesos digitales |
|---|---:|---:|
| Cráneo, oído y mandíbula | 28 | `head`, `jaw` |
| Hioides | 1 | va con el cuello |
| Cuello | 7 | `neck_01`, `neck_02` |
| Espalda, costillas y esternón | 42 | `spine_01` a `spine_05` |
| Cadera, sacro y cóccix | 4 | `pelvis` |
| Dos hombros, brazos y manos | 64 | 46 (23 por lado) |
| Dos piernas y pies | 60 | 8 (4 por lado) |
| **Total** | **206** | |

Los 46 de brazos y manos son, por lado: clavícula, brazo, antebrazo y mano (4), palma (4) y dedos (15). Se suman los dos ojos, que no son huesos pero giran, y la raíz: 1 raíz + 1 cadera + 5 espalda + 3 cuello y cabeza + 46 + 8 + 3 de cara = **67**.

El maniquí de Unreal Engine 5 usa la misma idea: 5 de espalda, 2 de cuello, palmas y torsión en cada brazo y pierna [5]. Por eso se conservan sus nombres.

### Cómo leer las posiciones

- Es una mujer de **173 cm** descalza, la V1, medida en `ella_base.glb`.
- Centímetros desde el piso, entre los pies. **Lado:** positivo es la izquierda de la persona. **Frente:** positivo es hacia adelante.
- El punto es donde **empieza** el hueso, o sea, donde está la articulación.
- El lado derecho es igual, con el **Lado** en negativo.
- La V1 descansa con los brazos abajo y los antebrazos al frente. **En otro cuerpo o en otra postura no copies las coordenadas de los brazos:** usa la columna «Dónde va» y los largos, que no cambian con la postura.
- Para otra estatura, multiplica todo por la estatura entre 173. Es un punto de partida; después cada articulación se acomoda en el cuerpo real.

### Centro del cuerpo: 13 huesos

| Hueso | Cuelga de | Lado | Alto | Frente | Alto entre estatura | Largo al siguiente | Dónde va | Huesos reales | Origen |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| `root` | – | 0.0 | 0.0 | 0.0 | 0.0 % | – | En el piso, entre los pies | Ninguno | D |
| `pelvis` | `root` | 0.0 | 94.0 | 1.9 | 54.3 % | – | Centro de la cadera, un poco arriba de la línea entre los dos fémures | 2 huesos de la cadera, sacro y cóccix | M |
| `spine_01` | `pelvis` | 0.0 | 101.0 | -2.6 | 58.4 % | 6.5 | Parte baja de la espalda | Sacro y quinta lumbar | M |
| `spine_02` | `spine_01` | 0.0 | 107.2 | -0.6 | 62.0 % | 8.6 | A la altura del hueso de la cadera por atrás | Lumbares, desde L5 | M |
| `spine_03` | `spine_02` | 0.0 | 115.7 | 0.8 | 66.9 % | 13.4 | Cintura | Lumbares altas, desde L3 | M |
| `spine_04` | `spine_03` | 0.0 | 128.8 | -1.8 | 74.5 % | 8.9 | Bajo el pecho | Torácicas, cerca de T9 | [1] |
| `spine_05` | `spine_04` | 0.0 | 137.7 | -0.9 | 79.6 % | – | Pecho alto, casi a la altura de los hombros | Torácicas altas, cerca de T4 y T5; costillas y esternón | D |
| `neck_01` | `spine_05` | 0.0 | 146.7 | -0.1 | 84.8 % | 3.7 | Base del cuello | Cervicales bajas, desde C7 | M |
| `neck_02` | `neck_01` | 0.0 | 150.1 | 1.3 | 86.8 % | 8.8 | Mitad del cuello | Cervicales medias, cerca de C5 | [1] |
| `head` | `neck_02` | 0.0 | 158.4 | 4.1 | 91.6 % | – | Donde el cráneo se apoya en el cuello, entre las orejas | Cráneo | M |
| `jaw` | `head` | 0.0 | 158.9 | 5.4 | 91.8 % | – | Enfrente de la oreja, donde se siente moverse al abrir la boca | Mandíbula | [1] |
| `eye` | `head` | 3.0 | 161.5 | 12.4 | 93.4 % | – | Centro exacto de la esfera del ojo | Globo del ojo | M |

`eye_r` es igual a `eye`, con el Lado en −3.0. Las vértebras se calcularon con las alturas del modelo de espalda de MyoSuite [6]; son aproximadas, de una vértebra más o menos.

### Brazo y mano: 23 por lado, 46 en total

| Hueso | Cuelga de | Lado | Alto | Frente | Alto entre estatura | Largo al siguiente | Dónde va | Huesos reales | Origen |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| `clavicle` | `spine_05` | 2.5 | 139.3 | 2.4 | 80.5 % | 14.6 | Junto al hoyito de la garganta | Clavícula y omóplato | M |
| `upperarm` | `clavicle` | 17.0 | 137.6 | 2.1 | 79.5 % | 27.9 | Centro de la bola del hombro, no la orilla | Húmero | M |
| `lowerarm` | `upperarm` | 36.0 | 117.2 | 2.7 | 67.7 % | 24.9 | Centro del codo, a la mitad de su grueso | Radio y cúbito | M |
| `hand` | `lowerarm` | 48.4 | 103.3 | 19.2 | 59.7 % | – | Centro de la muñeca, en el pliegue | 8 huesos de la muñeca | M |
| `thumb_01` | `hand` | 48.8 | 102.4 | 23.1 | 59.2 % | 3.9 | Base del pulgar, junto a la muñeca | Metacarpiano del pulgar | [2] [7] |
| `thumb_02` | `thumb_01` | 46.3 | 101.2 | 25.9 | 58.5 % | 3.0 | Nudillo del pulgar | Falange del pulgar | [2] [7] |
| `thumb_03` | `thumb_02` | 45.3 | 99.9 | 28.4 | 57.7 % | – | Doblez del pulgar | Punta del pulgar | M |
| `index_metacarpal` | `hand` | 49.0 | 102.4 | 21.1 | 59.2 % | 6.8 | Dentro de la palma, cerca de la muñeca | Metacarpiano · índice | [2] [3] |
| `index_01` | `index_metacarpal` | 50.7 | 99.5 | 27.0 | 57.5 % | 3.9 | Centro del nudillo | Primera falange · índice | [2] |
| `index_02` | `index_01` | 51.4 | 97.4 | 30.2 | 56.3 % | 2.3 | Doblez de en medio | Segunda falange · índice | M |
| `index_03` | `index_02` | 51.4 | 95.8 | 31.8 | 55.4 % | – | Doblez junto a la uña | Punta · índice | M |
| `middle_metacarpal` | `hand` | 49.4 | 102.0 | 20.9 | 59.0 % | 6.5 | Dentro de la palma, cerca de la muñeca | Metacarpiano · medio | [2] [3] |
| `middle_01` | `middle_metacarpal` | 52.2 | 98.5 | 25.7 | 56.9 % | 4.4 | Centro del nudillo | Primera falange · medio | [2] |
| `middle_02` | `middle_01` | 53.4 | 95.3 | 28.4 | 55.1 % | 2.6 | Doblez de en medio | Segunda falange · medio | M |
| `middle_03` | `middle_02` | 53.6 | 93.2 | 30.0 | 53.9 % | – | Doblez junto a la uña | Punta · medio | M |
| `ring_metacarpal` | `hand` | 49.7 | 101.7 | 20.7 | 58.8 % | 5.8 | Dentro de la palma, cerca de la muñeca | Metacarpiano · anular | [2] [3] |
| `ring_01` | `ring_metacarpal` | 52.7 | 98.0 | 24.1 | 56.6 % | 4.1 | Centro del nudillo | Primera falange · anular | [2] |
| `ring_02` | `ring_01` | 54.3 | 94.8 | 26.1 | 54.8 % | 2.4 | Doblez de en medio | Segunda falange · anular | M |
| `ring_03` | `ring_02` | 54.7 | 92.7 | 27.2 | 53.6 % | – | Doblez junto a la uña | Punta · anular | M |
| `pinky_metacarpal` | `hand` | 50.0 | 101.2 | 20.4 | 58.5 % | 5.3 | Dentro de la palma, cerca de la muñeca | Metacarpiano · meñique | [2] [3] |
| `pinky_01` | `pinky_metacarpal` | 53.0 | 97.3 | 22.4 | 56.3 % | 3.2 | Centro del nudillo | Primera falange · meñique | [2] |
| `pinky_02` | `pinky_01` | 54.2 | 94.6 | 23.5 | 54.7 % | 1.6 | Doblez de en medio | Segunda falange · meñique | M |
| `pinky_03` | `pinky_02` | 54.3 | 93.1 | 24.1 | 53.8 % | – | Doblez junto a la uña | Punta · meñique | M |

### Pierna: 4 por lado, 8 en total

| Hueso | Cuelga de | Lado | Alto | Frente | Alto entre estatura | Largo al siguiente | Dónde va | Huesos reales | Origen |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| `thigh` | `pelvis` | 9.4 | 92.7 | 1.5 | 53.6 % | 42.0 | Centro de la bola de la cadera, no el costado | Fémur | M |
| `calf` | `thigh` | 14.1 | 51.1 | 4.8 | 29.5 % | 44.4 | Centro de la rodilla, detrás de la rótula | Tibia, peroné y rótula | M |
| `foot` | `calf` | 16.8 | 6.9 | 2.0 | 4.0 % | 12.5 | Centro del tobillo, entre los dos huesitos | 7 huesos del tobillo y 5 del empeine | M |
| `ball` | `foot` | 17.5 | 1.1 | 13.1 | 0.6 % | – | Donde dobla el pie al ponerse de puntas | 14 huesos de los dedos del pie | M |

### Los 16 de torsión: 8 por lado

| Hueso | Lado | Alto | Frente | Lugar |
|---|---:|---:|---:|---|
| `upperarm_twist_01` | 23.4 | 130.8 | 2.3 | A 1/3 del camino |
| `upperarm_twist_02` | 29.7 | 124.0 | 2.5 | A 2/3 del camino |
| `lowerarm_twist_01` | 40.2 | 112.5 | 8.2 | A 1/3 del camino |
| `lowerarm_twist_02` | 44.3 | 107.9 | 13.7 | A 2/3 del camino |
| `thigh_twist_01` | 10.9 | 78.8 | 2.6 | A 1/3 del camino |
| `thigh_twist_02` | 12.5 | 64.9 | 3.7 | A 2/3 del camino |
| `calf_twist_01` | 15.0 | 36.4 | 3.9 | A 1/3 del camino |
| `calf_twist_02` | 15.9 | 21.6 | 3.0 | A 2/3 del camino |

Nadie los anima a mano. Se calculan solos: cuando la muñeca gira, reparten el giro a lo largo del antebrazo. Ponerlos a 1/3 y 2/3 es decisión de diseño.

### Tres cosas que salieron al medir la V1

1. **Los nudillos estaban demasiado cerca de la punta.** Del nudillo al primer doblez había 2.4 cm en el índice, 3.4 en el medio, 2.9 en el anular y 2.1 en el meñique. En radiografías de adultos miden 3.9, 4.4, 4.1 y 3.2 [2]. La tabla de arriba ya trae el nudillo corregido.
2. **El pulgar también se corrigió,** con 3.9 cm en su primer hueso [7] y 3.0 en el segundo [2].
3. **La rodilla puede estar un poco alta.** En la V1 la pierna mide 1.06 veces el muslo; en el modelo de la Universidad de Stanford mide 0.98 [8]. Serían 1.6 cm más abajo. Ese modelo es una referencia, no una regla: se revisa con una foto de lado antes de moverla. Aquí se dejó como está.

### Los 10 puntos de agarre

No doblan piel; dicen dónde se pone un objeto. No son parte de los 83.

| Punto | Cuelga de | Dónde va |
|---|---|---|
| `agarre_l`, `agarre_r` | `hand` | Centro de la palma, sobre la piel, a media distancia entre muñeca y nudillo del medio |
| `pinza_l`, `pinza_r` | `hand` | Donde se tocan las yemas del pulgar y el índice |
| `boca` | `head` | Lado 0, Alto 154.8, Frente 13.6: centro de los dientes (M) |
| `lentes` | `head` | Lado 0, Alto 161.5, Frente 14: al nivel de los ojos (M) |
| `sombrero` | `head` | Lado 0, Alto 173: punto más alto de la cabeza (M) |
| `espalda` | `spine_05` | Sobre la piel, entre los omóplatos |
| `cadera_l`, `cadera_r` | `pelvis` | Sobre la ropa, al lado de `thigh` |

### Extras, sólo en la versión fina y según la prenda (D)

- Pelo largo: 6 a 12 huesos.
- Falda, vestido o bata: 8 a 12.
- Aretes o collar largo: 1 a 3.

### Para que la isla los entienda

| Isla hoy | Aquí |
|---|---|
| `pelvis` | `pelvis` |
| `columna`, `columna1`, `columna2` | `spine_01`, `spine_03`, `spine_05` |
| `cuello`, `cabeza` | `neck_01`, `head` |
| `clavicula_d`, `brazo_d`, `antebrazo_d`, `mano_d` | `clavicle_r`, `upperarm_r`, `lowerarm_r`, `hand_r` |
| `muslo_d`, `pierna_d`, `pie_d`, `punta_d` | `thigh_r`, `calf_r`, `foot_r`, `ball_r` |
| Lo mismo con `_i` | Lo mismo con `_l` |

**Antes de cerrarlo:** imprimir los nombres que trae hoy el cuerpo del creador en Unreal y compararlos con esta lista. Si uno se llama distinto, gana el nombre de Unreal y se corrige esta tabla.

## 4. Las 65 articulaciones y hasta dónde doblan

**El número exacto: 65 articulaciones, con 113 ejes de giro.** Son los 67 huesos que mueven, menos la raíz y la cadera, que llevan a toda la persona. Un eje es una dirección en la que algo gira: el codo de este esqueleto tiene 2 (doblar y girar la palma) y el hombro 3.

| Grupo | Articulaciones | Ejes de cada una | Ejes |
|---|---:|---|---:|
| Espalda | 5 | 3 | 15 |
| Cuello y cabeza | 3 | 3 | 9 |
| Clavículas | 2 | 3 | 6 |
| Hombros | 2 | 3 | 6 |
| Codos con antebrazo | 2 | 2 | 4 |
| Muñecas | 2 | 2 | 4 |
| Palmas | 8 | 1 | 8 |
| Pulgares | 6 | 3 en la base, 1 y 1 | 10 |
| Los otros dedos | 24 | 2 en el nudillo, 1 y 1 | 32 |
| Caderas | 2 | 3 | 6 |
| Rodillas | 2 | 1 | 2 |
| Tobillos | 2 | 2 | 4 |
| Puntas del pie | 2 | 1 | 2 |
| Mandíbula | 1 | 1 que gira; lo demás se desliza | 1 |
| Ojos | 2 | 2 | 4 |
| **Total** | **65** | | **113** |

**No hay un total único de articulaciones del cuerpo real:** cambia según lo que se cuente, y no encontré una fuente que lo fije. Por eso aquí se cuentan las del esqueleto digital.

### Topes, en grados

Ningún movimiento los pasa. Donde las fuentes no coinciden se dice cuál se escogió.

| Articulación | Hacia adelante o doblar | Hacia atrás o estirar | A los lados | Girar | Fuente |
|---|---:|---:|---:|---:|---|
| Cuello y cabeza, sumados | 45 | 45 | 45 | 80 | [9]; el modelo [6] da 50, 60 y 80 |
| Espalda, sumada | 77 | 30 | 30 | 30 | Doblar [6], aunque [10] permite 90; lo demás [10] |
| Clavícula | 25 | 25 | 35 arriba, 10 abajo | 40 hacia atrás | [11]: 15 a 30, 30 a 45, 5 a 15 y 30 a 55 |
| Hombro con clavícula | 170 | 60 | 170 | 70 adentro, 90 afuera | [9] [12]: mujeres 172, hombres 169 |
| Codo | 150 | 0 | – | – | [12]: mujeres 150, hombres 145 |
| Antebrazo | – | – | – | 80 por lado | [13] |
| Muñeca | 80 | 70 | 20 al pulgar, 30 al meñique | – | [14] y [9] |
| Palma, índice y medio | 11 y 7 | 0 | – | – | [15], recorrido completo |
| Palma, anular y meñique | 20 y 27 | 0 | – | – | [15]; en una persona viva midieron menos: 8 y 15 |
| Nudillo | 90 | 10; hasta 45 al apoyar la mano | 15 | – | [14] [16] [6] |
| Dedo, a la mitad | 100 | 0 | – | – | [14] |
| Dedo, en la punta | 80 | 5 | – | – | [14] [16] |
| Pulgar, base | 22 | 20 | 51 | 8 por lado | [17] |
| Pulgar, nudillo | 55 | 0 | – | – | [18] |
| Pulgar, punta | 80 | 25 | – | – | [18] y [6] |
| Cadera | 130 | 17 | 45 afuera, 30 adentro | 45 por lado | [12] y [13]; mujeres 134 |
| Rodilla | 138 | 0 | – | – | [12]: mujeres 142, hombres 138 |
| Tobillo | 20 punta arriba | 55 punta abajo | 35 adentro, 15 afuera | – | [13] y [12] |
| Punta del pie | 35 abajo | 70 arriba | – | – | [19] |
| Mandíbula | abre 32; hombres 34 | – | se desliza 9 mm | – | [20] y [21] |
| Ojo | 47 abajo | 28 arriba | 45 afuera, 44 adentro | – | [22] |

**Ojo con el uso normal:** varios topes se midieron con alguien ayudando a doblar, así que son el límite, no lo cotidiano. Para gestos diarios conviene no pasar del 80 % (D). En el tobillo hacia arriba, el 20 es el valor de tabla [13]; en 674 personas medidas el promedio fue de 13 [12].

### Cómo se reparte la espalda y el cuello

| Hueso | Adelante | Atrás | Lado | Girar |
|---|---:|---:|---:|---:|
| `spine_01` | 15 | 6 | 5 | 2 |
| `spine_02` | 22 | 8 | 9 | 3 |
| `spine_03` | 22 | 9 | 9 | 5 |
| `spine_04` | 9 | 4 | 4 | 10 |
| `spine_05` | 9 | 3 | 3 | 10 |
| `neck_01` | 15 | 15 | 15 | 15 |
| `neck_02` | 15 | 15 | 15 | 15 |
| `head` | 15 | 15 | 15 | 50 |

En la espalda, 59 de los 77 grados hacia adelante salen de las lumbares, según el modelo [6]. Que el «sí» y el «no» se hagan arriba del cuello viene de [4]. El reparto exacto entre huesos es decisión de diseño.

### Lo que corregí de la primera versión

| Dato | Decía | Lo que dicen las fuentes |
|---|---:|---:|
| Mandíbula, abrir | 25 | 32 a 34 |
| Ojo hacia abajo | 35 | 47 |
| Cadera hacia atrás | 25 | 17 |
| Cadera hacia adelante | 120 | 130 a 134 |
| Pulgar, doblar la base | 50 | 22 |
| Espalda al girar | 45 | 30 |
| Clavícula adelante y atrás | 15 | 15 a 30 |
| Nudillo hacia atrás | 30 | 10 solo, 45 con apoyo |
| Cambiar de postura al estar de pie | cada 8 a 20 s | cada 30 a 60 s |

### Reglas para que no parezca robot

- Codo y rodilla nunca doblan al revés. Se dejan 3 a 5 grados de flojedad, nunca 100 % rectos (D).
- **Al levantar el brazo sube también el hombro:** cerca de 1 grado del omóplato por cada 2 del brazo. Es un promedio; cambia de persona a persona, y en los primeros 30 grados casi sólo se mueve el brazo [23].
- El giro de cabeza se reparte: ojos primero, luego cabeza, luego pecho (D).
- Los dedos no se cierran parejos: el meñique va un poco adelante y el índice un poco atrás (D).

**Formas de corrección (D).** Donde el doblez aplasta la piel se agregan 14: codo, rodilla, hombro arriba, hombro adelante, cadera al sentarse y muñeca, por lado (12), más pecho y panza al respirar (2).

## 5. La cara: 52 movimientos

Es la lista completa que publica Apple para leer una cara [24], así que sirve para animar a mano, por voz o con cámara.

| Zona | Movimientos | Cuántos |
|---|---|---:|
| Ojos, por lado | `eyeBlink`, `eyeLookDown`, `eyeLookIn`, `eyeLookOut`, `eyeLookUp`, `eyeSquint`, `eyeWide` | 14 |
| Mandíbula | `jawForward`, `jawLeft`, `jawRight`, `jawOpen` | 4 |
| Boca | `mouthClose`, `mouthFunnel`, `mouthPucker`, `mouthLeft`, `mouthRight`, `mouthRollLower`, `mouthRollUpper`, `mouthShrugLower`, `mouthShrugUpper` | 9 |
| Boca, por lado | `mouthSmile`, `mouthFrown`, `mouthDimple`, `mouthStretch`, `mouthPress`, `mouthLowerDown`, `mouthUpperUp` | 14 |
| Cejas | `browInnerUp`, más `browDown` y `browOuterUp` por lado | 5 |
| Cachetes | `cheekPuff`, más `cheekSquint` por lado | 3 |
| Nariz, por lado | `noseSneer` | 2 |
| Lengua | `tongueOut` | 1 |
| **Total** | | **52** |

Los 6 de la isla salen de aquí:

| Isla | Aquí |
|---|---|
| `parpadeo` | los dos `eyeBlink` |
| `sonrisa` | los dos `mouthSmile`, con algo de `cheekSquint` |
| `cejas` | `browInnerUp` y los dos `browOuterUp` |
| `boca` | `jawOpen` |
| `mira_x`, `mira_y` | girar `eye_l` y `eye_r` |

**Lo que hace buena una sonrisa:** suben los cachetes, se entrecierran un poco los ojos y un lado empieza antes que el otro. Si sólo se mueve la boca, se ve falsa.

**Para hablar:** 12 formas de boca hechas con los 52 (D). Los labios se cierran por completo en la P, la B y la M.

**Cuidado:** los retoques de la cara (`retoques.json`) se aplican primero y los gestos se suman encima. Revisar que los párpados cierren del todo y que los dientes no se asomen por el labio.

## 6. Lo que hace que se vea vivo

Esto pesa más que tener muchas acciones. Va prendido siempre, debajo de todo.

### Los ritmos, con fuente

| Qué | Cuánto | Fuente |
|---|---|---|
| Respirar en calma | 12 a 18 por minuto; 14 es lo típico | [4] |
| Respirar al máximo esfuerzo | 36 por minuto en promedio, casi nunca más de 50 | [25] |
| Parpadear en reposo | 17 por minuto: uno cada 3.5 s | [26] |
| Parpadear platicando | 26 por minuto: uno cada 2.3 s | [26] |
| Parpadear leyendo | 4.5 por minuto: uno cada 13 s | [26] |
| Lo que dura un parpadeo | 0.1 a 0.4 s | [27] |
| Los ojos al ver un lugar | cerca de 3 paradas por segundo, de 0.3 s cada una | [28] |
| Cambiar de postura al estar de pie | 1 a 2 veces por minuto | [29] |
| Caminar | 1.30 m por segundo, 119 pasos por minuto, paso de 66 cm | [30] |
| Correr | 156 a 170 pasos por minuto | [31] |

Los pasos se miden por persona: la velocidad se ajusta con el largo de su pierna para que el pie no patine. No encontré una fuente seria para trotar, así que se decide mirando.

### Las reglas

1. **Respira.** Se nota en pecho, panza y hombros.
2. **Parpadea** sin ritmo fijo: la tabla da el promedio y cada pausa se sortea.
3. **Los ojos saltan,** no se deslizan. Cuánto se queda viendo a alguien, entre medio segundo y 3 segundos, es decisión de diseño.
4. **Cambia el peso** de una pierna a otra.
5. **Nada empieza ni termina en seco.** Hay preparación, acción y regreso.
6. **Las partes no llegan juntas.** Primero la cadera, luego el pecho, el hombro, el codo, la mano y al final los dedos.
7. **Los pies no patinan.** Pie apoyado, pie quieto.
8. **La mano toca de verdad.** El vaso se agarra por fuera, no se atraviesa.
9. **Ningún gesto sale idéntico dos veces.** Tamaño y rapidez varían un 10 % cada vez (D).
10. **Los errores chiquitos:** acomodarse, dudar, equivocarse de pie, reírse solo.

**Tres niveles para casi todo (D):**

| Nivel | Tamaño | Rapidez | Respiración |
|---|---:|---:|---|
| Suave | 0.7 | 0.8 | Lenta |
| Intermedio | 1.0 | 1.0 | Normal |
| Agitado | 1.3 | 1.25 | Rápida y visible |

La isla ya usa esto en su carácter (`amplio` y `prisa`), así que se conecta directo.

## 7. La biblioteca de movimientos

### Por capas

Cada persona puede hacer varias cosas a la vez, porque cada capa manda en su parte:

| Capa | Qué manda | Ejemplo |
|---|---|---|
| 1. Base | Piernas, cadera, columna | Sentado, caminando, flotando |
| 2. Brazos | Hombro a muñeca | Llevar la copa a la boca |
| 3. Manos | Dedos | Agarrar una copa por el tallo |
| 4. Cara | Los 52 movimientos | Gusto |
| 5. Mirada | Ojos, cabeza, algo de pecho | Ver a quien habla |
| 6. Vida | Respiración, peso, parpadeo | Siempre |

### Qué se anima

Las cantidades son plan de trabajo (D).

| Grupo | Cuántos | Incluye |
|---|---:|---|
| Desplazarse | 36 | Caminar en 6 maneras, trotar, correr, girar, arrancar, frenar, escaleras, de lado, atrás, gatear, sobre arena y con agua a la rodilla |
| Estar de pie | 16 | Peso, recargarse, esperar, asomarse |
| Sentarse, acostarse y levantarse | 40 | Silla, banco alto, camastro, arena, cama, piso, con sus entradas y salidas |
| Agua | 28 | Flotar, tres estilos de nado, clavado, buceo, aletas, salir, tabla y remo |
| Esfuerzo y deporte | 36 | Brincar, trepar, cargar, empujar, lanzar, atrapar, patear |
| Baile, yoga y calma | 24 | 12 de baile y 12 de estiramiento |
| Entre dos | 24 | Abrazo, beso en la mejilla, de la mano, brindar, bailar, ayudar a levantarse |
| Perder el equilibrio | 12 | Tropezar, resbalar, caer en agua o arena, recuperarse |
| Aire y cuerdas | 14 | Paracaídas, tirolesa, columpio, hamaca |
| Oficio | 10 | Charola, tender cama, barrer, servir |
| **Total** | **240** | |

Aparte van **40 formas de mano** (suelta, puño, señalar, pellizco, vaso, copa, taza, popote, tenedor, cuchillo, cuchara, celular, llave, perilla, palanca, cuerda, remo, volante, pelota, libro, pluma, botón, tela, mano ajena y demás) y **30 caras** (10 emociones en sus tres niveles).

Todo lo demás es una receta que combina esas piezas.

### Cómo se escribe una acción

En un solo archivo, `movimientos/acciones.json`, un renglón por acción:

```json
{
  "id": 417,
  "nombre": "beber",
  "base": ["de_pie", "sentado", "caminando_lento"],
  "brazo": { "lado": "d", "va": ["objeto", "boca", "objeto"], "tiempos": [0, 0.9, 2.2, 3.2] },
  "mano": "vaso",
  "cara": "neutra",
  "mirada": "objeto_luego_frente",
  "objeto": "vaso",
  "dura": 3.6,
  "niveles": ["suave", "intermedio", "agitado"],
  "se_corta": true,
  "sigue": ["dejar_en_mesa", "limpiarse_labios"]
}
```

- **La mano busca un punto, no un ángulo.** Se le dice «ve a la boca» y el brazo se calcula solo. Así funciona igual en una persona de 1.55 y en una de 1.95. La isla ya trabaja así en `gestos.js`, y sus gestos se pueden traer casi directo.
- **`se_corta`** dice si se puede interrumpir. Un abrazo no se corta a la mitad.
- **Todo gesto tiene salida** a una postura normal en menos de medio segundo.

### De dónde salen

1. Lo que ya hay: `fabrica/clips/` y los gestos de la isla.
2. Hechos con código, para manos, cara, mirada y casi todos los brazos.
3. Capturas de movimiento con licencia que permita publicarlas. El repositorio es público: aunque una sea gratis para usar, hay que confirmar que se pueda redistribuir. Todo se anota en `CREDITOS.md`.
4. Video de una persona que dé su permiso, para lo que no exista.

### Peso

**Medido:** los dos movimientos que ya existen pesan 8 a 9 KB por segundo con 55 huesos. Con 67 huesos, 240 movimientos de 3 segundos en promedio pesarían unos 7 MB.

**La meta es menos de 4 MB en total (D),** quitando cuadros que no aportan, y en paquetes: básico, restaurante, playa, agua, aventura y oficio. Al entrar sólo se baja el básico.

## 8. Tres versiones de cada avatar

### Lo que pesan hoy, medido

| Archivo | Peso | Triángulos | Huesos | Gestos |
|---|---:|---:|---:|---:|
| V1 vestida (`ella.glb`) | 6.0 MB | 71,416 | 55 | 6 |
| V1 en ropa base (`ella_base.glb`) | 5.5 MB | 75,770 | 55 | 6 |
| Gente de la isla, 36 personas | 0.79 MB en promedio | 15,789 en promedio | 22 | 6 |

**En qué se van los 6.0 MB de la V1:** forma 3.4, fotos de piel y ropa 1.6, gestos 0.8 y movimientos 0.1.

**El dato que manda:** sus 6 gestos pesan 0.8 MB. Por regla de tres, 52 pesarían unos 6.7 MB, y el avatar llegaría a cerca de **12 MB sin comprimir**. Los gestos hay que guardarlos sólo donde la cara se mueve, y comprimirlos.

### Metas

Son metas, no medidas. Se cambian por la medida real al terminar las fases 2 y 6.

| Versión | Se usa a | Huesos | Cara | Triángulos | Peso, meta |
|---|---|---:|---:|---:|---:|
| Cerca | Menos de 4 m, y el propio | 83 y extras | 52 | 45,000 a 70,000 | 6 MB o menos, ya comprimido |
| Media | 4 a 15 m | 38 | 12 | 12,000 a 18,000 | menos de 1 MB |
| Lejos | Más de 15 m | 22 | 0 | 1,500 a 3,000 | menos de 100 KB |

- **La media es alcanzable:** la gente de la isla ya pesa 0.79 MB con esa cantidad de triángulos.
- **Media, 38 huesos:** raíz, cadera, 3 de espalda, cuello y cabeza (7); brazos (8); piernas (8); mandíbula y ojos (3); y en cada mano pulgar, índice y los otros tres juntos, con 2 huesos cada uno (12).
- **Lejos, 22 huesos:** los mismos que ya usa la isla.
- Las tres salen solas del mismo original. Nadie las hace a mano.
- Cuántas se ven de cerca a la vez no se sabe todavía. Se empieza probando con 1 o 2 en celular y 4 a 6 en computadora, en un teléfono real. Un celular simulado no cuenta.
- **Texturas:** sin comprimir, una de 4096 ocupa 89 MB de memoria y una de 2048, 22 MB (cuenta directa). Por eso van en KTX2: 2048 en la cara y 1024 en lo demás.

## 9. Ropa y pelo

- **Siempre vestidos.** La ropa interior o deportiva es parte del cuerpo y no se quita. Al cambiarse, la prenda nueva aparece antes de que se vaya la anterior, detrás de una puerta, biombo o toalla.
- **Bañarse** es en traje de baño.
- **Cada prenda se amarra al mismo esqueleto,** así le queda a cualquier cuerpo.
- **Hoy la V2 borra la piel que tapa la ropa.** Para cambiar de ropa hay que guardar la piel completa y una lista, por prenda, de lo que esconde.
- **Prendas mínimas:** traje de baño, playa, casual, noche, gala, deporte, bata y uniforme.
- **Mojado y seco:** la piel brilla más, la tela se oscurece y el pelo se pega. Es un control de 0 a 1, no otro modelo.
- **Pelo:** 8 estilos para empezar. Se mueve con pocos huesos y sigue a la cabeza con un poco de retraso.

## 10. Lotes de 1,000 avatares únicos

### Cómo funciona

Los 12, los 10 minutos y los 200 son decisión de diseño.

1. Cada avatar tiene un número único que nunca se repite.
2. Sus estados son: **en revisión, libre, apartado, usado, retirado**.
3. Alguien entra y ve unos 12 libres. Escoge uno.
4. Queda **apartado 10 minutos**. Si confirma, pasa a **usado** para siempre. Si se va, regresa a libre.
5. El apartado se hace en un solo paso en la base de datos, para que dos personas no se queden con el mismo.
6. Cuando quedan **200 libres**, empieza el siguiente lote.
7. Si alguien borra su cuenta, su avatar se **retira**; no se le da a otro.

### Qué se guarda de cada uno

`numero`, `lote`, `estado`, `receta`, `huella`, `estatura`, `version_esqueleto`, `archivos`, `apartado_hasta`, `duenio` (un número interno, nunca nombre ni correo) y `fecha`.

### Cómo se asegura que sean únicos

- **Receta distinta:** se guarda su huella y no se admite repetida.
- **Cara distinta:** se comparan las medidas del rostro contra todos los anteriores. Si se parece demasiado a otra, se rechaza.
- **Conjunto distinto:** no se repite la combinación de cara, pelo, piel y complexión.
- **Vista humana:** hoja de 50 retratos por página, para que Ricardo quite los que no le gusten.
- **No se parecen a nadie real.** Ninguna receta parte de una persona conocida.

Hay que variar edad adulta, tono de piel, rasgos, complexión, estatura y pelo. Mil personas con la misma cara y otro peinado no son mil avatares.

### Cómo caben

Mil avatares completos, a 6 MB cada uno, son 6 GB. (6 MB es lo que pesa hoy la V1.) Si todos comparten la misma malla, el esqueleto, la ropa y los movimientos, cada persona sólo guarda **su diferencia**: forma, cara, piel y pelo. La meta es **1.5 MB por persona, o sea 1.5 GB por lote** (D).

### Dónde se crean

El creador propio trabaja en Unreal Engine y entrega el avatar terminado. La página no fabrica cuerpos: deja escoger uno libre y cambiarle ropa, pelo y color. Por eso el lote ya hecho es el camino correcto.

**Costo:** antes del lote se fabrican 20, se mide cuánto tarda y cuánto cuesta cada uno, y con ese número se cotizan los 1,000.

## 11. Qué se entrega a la isla

Cuando esté listo, se trae a la isla este paquete y nada más:

```
entrega/
  esqueleto.json        los 83 huesos, sus topes y la tabla de nombres
  movimientos/
    acciones.json       las recetas
    manos.json          las 40 formas
    caras.json          las 30 caras
    basico.glb  playa.glb  agua.glb  restaurante.glb  aventura.glb  oficio.glb
  avatares/
    indice.json         número, estatura y archivos
    0001/cerca.glb  media.glb  lejos.glb  retrato.webp
  CREDITOS.md
```

- 1 unidad es 1 metro, Y hacia arriba, el origen entre los pies.
- El esqueleto lleva **número de versión**. La isla rechaza un avatar de otra versión en vez de mostrarlo roto.
- La isla recibe el nombre de una acción y la ejecuta. La **matriz** de lugar, hora y carácter se hace allá.

**Qué dirá la matriz de la isla para cada acción:** en qué lugares se puede, a qué horas, con qué objeto, con cuántas personas, con qué ropa, con qué clima, qué tan seguido y qué carácter la hace más.

## 12. Las fases, en orden

Cada fase termina con su prueba. Sin prueba no se pasa a la siguiente.

### Fase 0 · Punto de partida
- [x] Imprimir los huesos y gestos que trae hoy el cuerpo del creador y compararlos con `esqueleto.json`.
- [ ] Guardar fotos, peso y triángulos de hoy, para comparar.

**Listo cuando:** hay una lista de lo que sobra y lo que falta contra los 83.

### Fase 1 · El esqueleto
- [x] Copiar `esqueleto.json` a `movimientos/`. Ya trae los 83 huesos, su lugar, su padre y sus topes.
- [x] Poner cada articulación donde dice la columna «Dónde va» de la sección 3 y revisar los largos de los dedos.
- [x] Foto de lado de la rodilla y de cada dedo doblado, para confirmar que doblan en su lugar.
- [ ] Cambiar `junta.py` para que conserve esqueleto y amarras, 4 por punto.
- [ ] Guardar la postura original y bajar los brazos con animación.
- [x] Probar cada articulación hasta su tope y fotografiar.

**Listo cuando:** las 65 articulaciones llegan a su tope sin huecos, sin piel que atraviese la ropa y sin que el codo o la rodilla se aplasten. La V2 se ve igual de bien que hoy estando quieta.

**Medido en la V5 (30-dic-2026):** 83 huesos, 65 articulaciones y 199 topes probados uno por uno. La costura del cuello abre 0.21 mm como máximo. Lo que Unreal corrige con otros 262 huesos quedó como formas que entran según el ángulo. No se usó `junta.py`: lo arma `fabrica/web/cinco.py`.

### Fase 2 · La cara
- [ ] Los 52 movimientos en la V2, con los retoques puestos.
- [x] 30 caras y 12 formas de boca.
- [x] Un panel en el estudio para mover cada uno.

**Listo cuando:** los párpados cierran, los labios se juntan, los dientes no se asoman y cinco personas reconocen al menos 8 de 10 emociones sin que se les diga cuál es.

**Medido en la V5:** 52 gestos, 30 caras (10 emociones en 3 niveles) más las de acción, y 12 formas de boca, todos con su barra en «Gestos». **Falta** la prueba de las cinco personas que reconozcan las caras: nadie de fuera las ha visto.

### Fase 3 · Que esté viva
- [x] Respiración, parpadeo, mirada, peso y dedos sueltos.
- [x] Tres minutos de pie sin repetir lo mismo.

**Listo cuando:** alguien la ve un minuto quieta y no dice que parece muñeco.

**Medido en la V5, tres minutos sin tocarla, dos corridas:** 19 y 22 parpadeos por minuto; 14 y 13 posturas y hábitos al azar; ningún tramo de 5 segundos se repitió exacto (el par más parecido difiere en promedio 1.1° por articulación, así que hay ratos de verdad quietos). **No cumple todavía:** pasa el peso de pierna 4 a 5 veces por minuto y la meta es 1 a 2.

### Fase 4 · Moverse y tocar
- [x] Caminar, correr, escaleras, sentarse y levantarse.
- [ ] Pies que no patinan y manos que llegan al objeto.
- [x] 40 formas de mano.

**Listo cuando:** el pie apoyado se mueve menos de 1 cm y la mano queda a menos de 1 cm del objeto, sin atravesarlo.

**Medido en la V5:** en 32 movimientos, el pie plantado se recorre menos de 1 cm en 31; el peor es `esperar_b`, 1.4 cm. De 121 contactos de mano medidos en el examen, 118 quedan a menos de 1 cm de su punto. Fallan: tomar el vaso (3.5 cm), palanca de la puerta (1.6 cm) y una vuelta de las agujetas (1.6 cm).

**Corregido el 30 de diciembre de 2026:** subir y bajar escaleras (120 y 121) y trepar al árbol (924) se rehicieron a partir de personas reales. Escalera de 7 escalones de 17.5 × 29 cm, un pie por escalón. El árbol tiene una rama por cada mano y cada pie. Medido cuadro por cuadro: ninguna rodilla se va hacia atrás, el pecho gira menos de 20° respecto a la cadera, el pie apoyado se recorre menos de 1 mm y las manos quedan a menos de 1 cm de su rama. También se encontró que en «Suave» y «Fuerte» el cuerpo y las manos llevaban relojes distintos: ya van juntos. Medidas las 50 en los tres niveles, 429 de 450 contactos (95 %) quedan a menos de 1 cm; los demás, a 4 cm o menos.

### Fase 5 · El examen
- [ ] Las 50 acciones de la sección 13, en tres cuerpos: bajo, medio y alto.

**Listo cuando:** pasan las 50 en los tres cuerpos.

**Cómo va en la V5:** las 50 acciones están hechas, corren completas y se revisaron en foto en **un solo cuerpo**, el de 173 cm. **Falta** probarlas en cuerpo bajo y alto, así que la fase no está cerrada. En 26 acciones no hay punto de contacto que medir; ésas sólo se juzgaron a ojo. Se repite con `web/cinco/index.html?foto=1`.

### Fase 6 · Entrar a la isla
- [ ] Las tres versiones del avatar.
- [ ] Probarla en la isla con gente alrededor, en computadora y en un celular real.

**Listo cuando:** la isla corre igual de fluida que antes, medido.

### Fase 7 · Veinte personas
- [ ] 10 mujeres y 10 hombres de verdad distintos, con la misma biblioteca.
- [ ] Medir tiempo y costo de cada uno.

**Listo cuando:** Ricardo aprueba los 20 y hay cotización para 1,000.

### Fase 8 · El primer lote de 1,000
- [ ] Fábrica automática, revisión de parecidos y hoja de retratos.
- [ ] Base de datos con apartado de 10 minutos.
- [ ] Prueba de 100 personas escogiendo a la vez.

**Listo cuando:** nadie se queda con un avatar repetido y Ricardo aprobó los retratos.

### Fase 9 · Las 2,500
Por tandas, con el orden de la sección 16. Cada tanda se publica cuando pasa su revisión.

**Primero la calidad.** Vale más un avatar con 50 acciones perfectas que mil con 2,500 a medias.

## 13. El examen de 50 acciones

Escogidas porque son las que rompen un cuerpo mal hecho. El número es el de la lista completa. La marca quiere decir: hecha y revisada en el cuerpo de 173 cm (V5); faltan el bajo y el alto.

**Cara**

- [x] 1 · Parpadear
- [x] 3 · Guiñar el ojo derecho
- [x] 264 · Soltar una carcajada
- [x] 272 · Llorar
- [x] 71 · Bostezar
- [x] 73 · Estornudar

**De pie**

- [x] 66 · Respirar
- [x] 86 · Cambiar el peso de pierna
- [x] 87 · Recargarse en una pared
- [x] 58 · Voltear al oír un ruido

**Moverse**

- [x] 106 · Caminar de lado
- [x] 120 · Subir escaleras
- [x] 121 · Bajar escaleras
- [x] 123 · Trotar
- [x] 124 · Correr
- [x] 130 · Tropezar y recuperarse
- [x] 135 · Gatear
- [x] 160 · Ponerse en cuclillas

**Sentarse y acostarse**

- [x] 143 · Cruzar la pierna
- [x] 145 · Levantarse a estirarse
- [x] 148 · Sentarse en la orilla
- [x] 161 · Hincarse
- [x] 133 · Levantarse del suelo
- [x] 168 · Dormir de lado

**Manos y objetos**

- [x] 397 · Usar tenedor y cuchillo
- [x] 417 · Beber
- [x] 420 · Traer una copa
- [x] 425 · Beber con popote
- [x] 435 · Escribir en el celular
- [x] 454 · Escribir en computadora
- [x] 471 · Abrir una puerta
- [x] 813 · Dar vueltas a una llave
- [x] 1089 · Amarrarse las agujetas
- [x] 343 · Abrocharse un botón
- [x] 364 · Peinarse

**Con otra persona**

- [x] 119 · Caminar de la mano
- [x] 302 · Abrazar
- [x] 295 · Saludar con beso en la mejilla
- [x] 1170 · Dar a probar con el tenedor en la boca del otro

**Agua y playa**

- [x] 370 · Secarse con la toalla
- [x] 495 · Nadar de crol
- [x] 498 · Flotar boca arriba
- [x] 502 · Echarse un clavado
- [x] 511 · Bucear
- [x] 513 · Remar
- [x] 1528 · Mover los dedos dentro de la arena
- [x] 354 · Ponerse bloqueador

**Esfuerzo y aire**

- [x] 924 · Trepar a un árbol
- [x] 2022 · Dirigir el paracaídas jalando de un lado
- [x] 1279 · Correr hacia el mar de la mano

**Qué se revisa en cada una:** pies, manos, ropa, codos y rodillas, mirada, entrada y salida. Se guarda un video corto de frente y de lado.

## 14. Reglas que no se rompen

1. **Siempre adultos.** En la lista hay 24 acciones con niños o bebés: aquí se hace sólo la parte del adulto.
2. **Siempre vestidos,** también al bañarse y al cambiarse.
3. **Nadie real.** Ninguna cara parte de una persona conocida.
4. **Una sola biblioteca** y un solo esqueleto. Ningún avatar trae movimientos propios.
5. **Se mide y se mira.** Nada se da por bueno sin foto o video.
6. **Los archivos de trabajo de Unreal no se suben** al repositorio público. Ahí sólo va el resultado.
7. **Ni llaves ni correos** en el repositorio.
8. **Lo que cueste dinero,** primero se cotiza.
9. **No se borra lo viejo:** la V1 y la V2 de hoy se conservan.
10. **Ningún número de memoria.** Lleva fuente, está medido o dice que es decisión de diseño.

## 15. Decisiones que le tocan a Ricardo

1. **Avatares con el tiempo:** ¿el avatar es de la persona para siempre, o se libera si no entra en un año? Aquí se propone para siempre.
2. **Opciones de cuerpo:** cuántas mujeres, cuántos hombres y si hay más opciones en cada lote de 1,000.

## 16. Qué necesita cada tema

Las tandas van en orden: cada una se apoya en la anterior.

| Tanda | Acciones | Fase que debe estar lista |
|---|---:|---|
| 1. Vida quieta | 299 | 3 |
| 2. Moverse | 158 | 4 |
| 3. Hablar y sentir | 206 | 2 y 3 |
| 4. Manos y objetos | 432 | 4 |
| 5. Ropa, aseo y cuarto | 224 | 4, con la ropa de la sección 9 |
| 6. Playa | 288 | 4 |
| 7. Agua | 296 | 4, con mojado y seco |
| 8. Entre dos | 150 | 5, con dos cuerpos de distinta estatura |
| 9. Oficio | 92 | 5 |
| 10. Aventura | 355 | 5 |
| **Total** | **2,500** | |

| Tema | Números | Tanda | Qué le exige al cuerpo |
|---|---|---:|---|
| Cara | 1 a 33 | 1 | 52 de cara |
| Ojos y mirada | 34 a 47 | 1 | ojos, cuello, párpados |
| Cabeza y cuello | 48 a 65 | 1 | cuello en 3 partes |
| Respirar y sentir | 66 a 83 | 1 | pecho, panza, hombros |
| Estar de pie | 84 a 96 | 1 | peso, cadera, pies |
| Caminar y moverse | 97 a 141 | 2 | pies que no patinan, escaleras |
| Sentarse | 142 a 162 | 2 | asientos de varias alturas |
| Acostarse y dormir | 163 a 179 | 2 | contacto con cama y arena |
| Brazos y manos | 180 a 200 | 1 | dedos, hombro, codo |
| Hablar | 201 a 239 | 3 | boca, manos, mirada |
| Escuchar y reaccionar | 240 a 261 | 3 | cara, cabeza |
| Emociones | 262 a 283 | 3 | cara y cuerpo juntos |
| Saludos | 284 a 301 | 3 | manos, mirada, otra persona |
| Cariño y compañía | 302 a 324 | 8 | contacto entre dos |
| Arreglarse | 325 a 357 | 5 | manos a la cara, pelo |
| Baño y aseo | 358 a 373 | 5 | llave, agua, toalla |
| Aliviar el cuerpo | 374 a 390 | 1 | manos sobre el cuerpo |
| Comer | 391 a 416 | 4 | cubiertos, boca, cachetes |
| Beber | 417 a 433 | 4 | vasos, copas, labios |
| Teléfono y objetos | 434 a 470 | 4 | pellizco, pulgares |
| Usar los espacios | 471 a 494 | 4 | puertas, perillas, barandales |
| Agua y playa | 495 a 519 | 7 | flotar, nadar |
| Música y baile | 520 a 541 | 10 | cadera, ritmo |
| Juegos y deporte | 542 a 565 | 10 | lanzar, atrapar, brincar |
| Yoga y calma | 566 a 576 | 10 | equilibrio, apoyo en manos |
| Trabajo del personal | 577 a 600 | 9 | charola, cama, limpieza |
| Suave, intermedio y agitado | 601 a 720 | 1 | los tres niveles |
| Maneras de caminar | 721 a 750 | 2 | estilos de paso |
| Maneras de sentarse y de estar | 751 a 770 | 2 | variantes de postura |
| Matices de la cara | 771 a 800 | 3 | 52 de cara, lados distintos |
| Manos finas | 801 a 830 | 4 | dedos uno por uno |
| Entre varias personas | 831 a 860 | 8 | varias personas a tiempo |
| Clima y hora del día | 861 a 885 | 3 | sol, frío, lluvia, viento |
| Comer y beber con más detalle | 886 a 910 | 4 | cubiertos, copa, servilleta |
| Naturaleza y animales | 911 a 935 | 6 | agacharse, mirar, tocar |
| Agua, deporte y aventura | 936 a 960 | 7 | nado, tabla, buceo |
| Personal con más oficio | 961 a 980 | 9 | herramientas |
| Cosas que nos hacen humanos | 981 a 1000 | 1 | errores, dudas, manías |
| Llegar a la isla | 1001 a 1025 | 4 | maletas, saludos, mirada |
| Descubrir el cuarto | 1026 a 1050 | 5 | puertas, telas, mirada |
| La cama y la noche en el cuarto | 1051 a 1075 | 5 | cama, sábana, almohada |
| La ropa y arreglarse para salir | 1076 a 1100 | 5 | prendas, botones, espejo |
| En el baño | 1101 a 1125 | 5 | llaves, cepillo, toalla |
| El desayuno y la mañana | 1126 a 1150 | 4 | taza, pan, cubiertos |
| En el restaurante | 1151 a 1175 | 4 | mesa, menú, cubiertos |
| En el bar | 1176 a 1200 | 4 | banco alto, copas |
| Café, té y postre | 1201 a 1225 | 4 | taza, cuchara |
| Cocinar en la villa y el asador | 1226 a 1250 | 4 | cuchillo, pinzas, calor |
| En la alberca | 1251 a 1275 | 7 | escalerilla, orilla, flotar |
| En la playa | 1276 a 1300 | 6 | arena, toalla |
| La noche, la fogata y la azotea | 1301 a 1325 | 3 | sentados en grupo, fuego |
| En el spa | 1326 a 1350 | 5 | camilla, bata, vapor |
| En la marina y los yates | 1351 a 1375 | 7 | equilibrio, barandal, cabo |
| La boutique y el arte | 1376 a 1400 | 4 | mirar de cerca, probarse |
| Jardines, caminos y mirador | 1401 a 1425 | 6 | flores, barandal, paso lento |
| Con los demás | 1426 a 1450 | 8 | turnos entre personas |
| Con las manos ocupadas y entre un movimiento y otro | 1451 a 1475 | 4 | objeto en una mano, transición |
| El personal y los que cuidan la isla | 1476 a 1500 | 9 | herramientas, charola |
| Llegar a la playa e instalarse | 1501 a 1524 | 6 | bolsa, sombrilla, toalla |
| Los pies en la arena | 1525 a 1549 | 6 | pies y dedos, arena |
| Jugar con la arena | 1550 a 1573 | 6 | manos, rodillas en arena |
| En la orilla | 1574 a 1597 | 6 | olas, equilibrio |
| Meterse al mar | 1598 a 1619 | 7 | agua a distintas alturas |
| Dentro del mar | 1620 a 1644 | 7 | flotar, nadar, olas |
| Salir del agua y secarse | 1645 a 1668 | 7 | mojado y seco, toalla |
| El sol y el bloqueador | 1669 a 1692 | 6 | manos sobre la piel, sombra |
| La sombra y el camastro | 1693 a 1713 | 6 | camastro, sombrilla |
| El viento de la playa | 1714 a 1737 | 6 | pelo y tela con viento |
| Comer y beber en la playa | 1738 a 1760 | 6 | manos con arena, coco |
| Conchas, animales y tesoros | 1761 a 1784 | 6 | agacharse, pellizco |
| Pelota y juegos en la playa | 1785 a 1809 | 10 | lanzar, atrapar, correr en arena |
| Tablas, remos y kayak | 1810 a 1834 | 7 | remo, equilibrio |
| Ver debajo del agua | 1835 a 1859 | 7 | visor, tubo, aletas |
| Familia y niños en la playa | 1860 a 1883 | 8 | sólo la parte del adulto |
| En pareja y con amigos en la playa | 1884 a 1906 | 8 | contacto entre dos |
| Fotos en la playa | 1907 a 1929 | 4 | celular, poses |
| El atardecer en la playa | 1930 a 1954 | 3 | calma, mirada lejos |
| Caminar, ejercitarse y calmarse junto al mar | 1955 a 1977 | 10 | correr, estirarse |
| Recoger, irse y quienes cuidan la playa | 1978 a 2000 | 9 | doblar, cargar, rastrillo |
| Caer en paracaídas | 2001 a 2025 | 10 | arnés, caída, aterrizaje |
| Volar sobre la isla | 2026 a 2050 | 10 | arnés, asiento, mandos |
| Colgarse y cruzar por cuerdas | 2051 a 2075 | 10 | cuerda, peso colgado |
| Subirse a un árbol | 2076 a 2100 | 10 | manos y pies que se agarran |
| Dentro de un árbol y en la casa del árbol | 2101 a 2125 | 10 | espacios chicos, escalera |
| Brincar | 2126 a 2150 | 10 | impulso, caída, rodillas |
| Bucear | 2151 a 2175 | 7 | equipo, burbujas, aletas |
| Caminar por el fondo del mar | 2176 a 2200 | 7 | paso lento, peso, burbujas |
| Chapotear | 2201 a 2225 | 7 | manos y pies en el agua |
| Bañarse | 2226 a 2250 | 5 | traje de baño, agua, jabón |
| Abrir y cerrar llaves | 2251 a 2275 | 4 | muñeca, perillas y palancas |
| Cortinas, ventanas y luz | 2276 a 2300 | 4 | botonera, tela, apagador |
| Sentarse y acostarse en la cama | 2301 a 2325 | 2 | colchón que cede |
| Cambiarse de ropa | 2326 a 2350 | 5 | prendas, biombo, siempre vestidos |
| Explorar la selva | 2351 a 2375 | 10 | terreno disparejo, ramas |
| Subir al volcán | 2376 a 2400 | 10 | subida, cansancio, bastón |
| Sobre ruedas por los caminos | 2401 a 2425 | 10 | volante, manubrio, pedales |
| La fiesta y la celebración | 2426 a 2450 | 8 | grupo, brindis, baile |
| Los segundos en que parece que no pasa nada | 2451 a 2475 | 1 | pausas y ajustes mínimos |
| Sobre el agua, detrás de una lancha | 2476 a 2500 | 10 | cuerda, tabla, tirones |

## 17. Las 2,500 acciones

La marca ✓ quiere decir que la acción ya existe en la isla (210 de 2,500), hecha con el esqueleto sencillo de 22 huesos: su receta sirve de punto de partida, pero hay que rehacerla con dedos y cara. El número es definitivo; es el `id` de cada acción.

### Cara

1. Parpadear ✓
2. Parpadear dos veces seguidas ✓
3. Guiñar el ojo derecho
4. Guiñar el ojo izquierdo
5. Entrecerrar los ojos por el sol
6. Abrir mucho los ojos
7. Cerrar los ojos con gusto
8. Sonreír ✓
9. Sonreír enseñando los dientes
10. Sonreír de lado
11. Sonreír con los ojos
12. Sonreír por compromiso
13. Aguantarse la risa
14. Levantar las cejas ✓
15. Levantar una sola ceja
16. Fruncir el ceño
17. Arrugar la nariz
18. Inflar los cachetes
19. Hacer trompita
20. Morderse el labio
21. Apretar los labios
22. Mojarse los labios
23. Sacar la lengua jugando
24. Abrir la boca de asombro
25. Apretar la mandíbula
26. Mover los labios según cada letra
27. Sonrojarse
28. Hacer pucheros
29. Poner cara de asco
30. Poner cara de duda
31. Poner cara de concentración
32. Mover los músculos de la cara al masticar
33. Tragar saliva

### Ojos y mirada

34. Mover los ojos hacia los lados ✓
35. Mover los ojos hacia arriba y abajo ✓
36. Ver a los ojos a quien habla ✓
37. Bajar la mirada ✓
38. Desviar la mirada por pena
39. Seguir con los ojos algo que se mueve
40. Mirar de reojo
41. Mirar de arriba a abajo
42. Poner los ojos en blanco
43. Buscar algo con la mirada
44. Leer moviendo los ojos
45. Ver la boca de quien habla
46. Perder la mirada pensando
47. Cambiar la pupila con la luz

### Cabeza y cuello

48. Asentir ✓
49. Asentir poquito ✓
50. Negar ✓
51. Ladear la cabeza ✓
52. Mirar alrededor ✓
53. Mirar a lo lejos ✓
54. Mirar hacia arriba ✓
55. Mirar al piso ✓
56. Voltear a ver a quien pasa ✓
57. Voltear al oír su nombre
58. Voltear al oír un ruido
59. Voltear por encima del hombro
60. Echar la cabeza atrás al reír
61. Apoyar la cabeza en el hombro de otro
62. Girar el cuello en círculos
63. Estirar el cuello ✓
64. Sacudir la cabeza para quitarse el agua
65. Seguir el ritmo con la cabeza

### Respirar y sentir

66. Respirar ✓
67. Respirar hondo ✓
68. Respirar agitado tras correr
69. Suspirar ✓
70. Resoplar ✓
71. Bostezar ✓
72. Contagiar el bostezo ✓
73. Estornudar
74. Toser
75. Tener hipo
76. Aclararse la garganta
77. Sonarse la nariz
78. Tiritar de frío
79. Sudar
80. Sentir la brisa ✓
81. Tener un escalofrío
82. Soplar algo caliente
83. Contener la respiración

### Estar de pie

84. Estar de pie ✓
85. Mecerse un poco ✓
86. Cambiar el peso de pierna ✓
87. Recargarse en una pared
88. Recargarse en un barandal
89. Recargarse en una barra
90. Pararse de puntitas
91. Balancearse sobre los talones
92. Pararse en un pie
93. Mover el pie con impaciencia
94. Cruzar los pies estando de pie
95. Hacer fila
96. Esperar el elevador

### Caminar y moverse

97. Caminar ✓
98. Caminar según su carácter ✓
99. Hacerse a un lado ✓
100. Rebasar a otro ✓
101. Detenerse y regresarse ✓
102. Arrancar a caminar con peso
103. Frenar con naturalidad
104. Girar en su lugar
105. Caminar hacia atrás
106. Caminar de lado
107. Caminar de puntitas
108. Caminar arrastrando los pies
109. Caminar en la arena hundiéndose
110. Caminar en el agua
111. Caminar sobre piedras cuidando el paso
112. Caminar cuesta arriba
113. Caminar cuesta abajo
114. Caminar con tacones
115. Caminar descalzo
116. Caminar con bastón
117. Caminar bajo la lluvia
118. Caminar abrazados
119. Caminar de la mano ✓
120. Subir escaleras
121. Bajar escaleras
122. Tomarse del pasamanos
123. Trotar
124. Correr
125. Correr a toda velocidad
126. Saltar en su lugar
127. Saltar hacia adelante
128. Saltar un charco
129. Brincar la cuerda
130. Tropezar y recuperarse
131. Resbalarse
132. Caerse
133. Levantarse del suelo
134. Agacharse para pasar
135. Gatear
136. Trepar una roca
137. Subir una escalera de mano
138. Cruzar un puente colgante con cuidado
139. Pasar entre la gente
140. Ceder el paso
141. Apurarse porque va tarde

### Sentarse

142. Sentarse ✓
143. Cruzar la pierna ✓
144. Recargarse en el respaldo ✓
145. Levantarse a estirarse ✓
146. Jalar la silla para sentarse
147. Acomodar la silla a otro
148. Sentarse en la orilla
149. Cambiar de postura en la silla
150. Subir los pies
151. Sentarse en un banco alto
152. Sentarse en un columpio
153. Mecerse en una mecedora
154. Mecerse en una hamaca
155. Sentarse a la orilla de la alberca
156. Mover los pies dentro del agua
157. Sentarse en el suelo ✓
158. Sentarse con las piernas cruzadas
159. Abrazarse la rodilla ✓
160. Ponerse en cuclillas ✓
161. Hincarse
162. Levantarse con esfuerzo

### Acostarse y dormir

163. Recostarse ✓
164. Doblar una rodilla acostado ✓
165. Tomar el sol ✓
166. Dormir ✓
167. Voltearse boca abajo
168. Dormir de lado
169. Darse vueltas en la cama
170. Taparse con la sábana
171. Acomodar la almohada
172. Quedarse dormido sentado
173. Cabecear de sueño
174. Roncar
175. Despertar
176. Apagar la alarma
177. Sentarse en la cama
178. Levantarse de la cama
179. Ponerse un antifaz para dormir

### Brazos y manos

180. Cruzar los brazos ✓
181. Poner las manos en la cintura ✓
182. Poner una mano en la cintura ✓
183. Meter las manos en los bolsillos ✓
184. Poner las manos atrás ✓
185. Juntar las manos ✓
186. Poner las manos en la nuca ✓
187. Poner los codos en la mesa ✓
188. Apoyar la barbilla ✓
189. Tamborilear los dedos ✓
190. Frotarse las manos ✓
191. Tronarse los dedos
192. Chasquear los dedos
193. Entrelazar los dedos
194. Cerrar el puño
195. Jugar con su anillo
196. Jugar con su pulsera
197. Contar con los dedos
198. Cruzar los dedos para la suerte
199. Tocar madera
200. Sentir una textura con la mano

### Hablar

201. Platicar ✓
202. Explicar con una mano ✓
203. Explicar con las dos ✓
204. Recalcar una idea ✓
205. Enumerar ✓
206. Decir «te cuento» ✓
207. Decir «así fue» ✓
208. Decir «así de grande» ✓
209. Decir «poquito» ✓
210. Decir «más o menos» ✓
211. Decir «no sé» ✓
212. Decir «ni modo» ✓
213. Decir «para nada» ✓
214. Señalar a quien habla ✓
215. Decir «ven acá» ✓
216. Decir «pase usted» ✓
217. Tener una idea ✓
218. Prometer ✓
219. Dar vueltas con la mano al hablar ✓
220. Imitar las olas ✓
221. Mostrar las palmas ✓
222. Llevarse la mano al pecho ✓
223. Pedir silencio ✓
224. Susurrar ✓
225. Señalar hacia allá ✓
226. Señalar hacia atrás ✓
227. Señalar al cielo ✓
228. Gritar de lejos
229. Llamar a alguien
230. Interrumpir
231. Imitar a otra persona
232. Contar un chiste
233. Dar indicaciones para llegar
234. Hacer comillas con los dedos
235. Pedir la palabra
236. Quedarse sin palabras
237. Trabarse y corregirse
238. Hablar con la boca tapada
239. Dar un discurso

### Escuchar y reaccionar

240. Pensar ✓
241. Decir «no me digas» ✓
242. Quedarse incrédulo ✓
243. Sorprenderse ✓
244. Taparse la cara ✓
245. Inclinarse para oír mejor ✓
246. Echarse para atrás ✓
247. Enternecerse ✓
248. Poner la mano en la oreja para oír
249. Darse un golpe en la frente
250. Asustarse y brincar
251. Cubrirse por reflejo
252. Taparse los oídos
253. Taparse los ojos
254. Taparse la nariz
255. Encogerse de hombros
256. Reconocer a alguien
257. Distraerse
258. Recordar algo de pronto
259. Aburrirse
260. Impacientarse
261. Calmar a otro con las manos

### Emociones

262. Reír ✓
263. Reír tapándose la boca ✓
264. Soltar una carcajada ✓
265. Reír hasta llorar
266. Celebrar ✓
267. Hacer señal de victoria ✓
268. Aplaudir ✓
269. Aplaudir de pie
270. Brincar de alegría
271. Desesperarse ✓
272. Llorar
273. Secarse las lágrimas
274. Emocionarse
275. Ponerse nervioso
276. Darle pena
277. Enojarse
278. Sentir orgullo
279. Sentir alivio
280. Sentir miedo
281. Sentir vértigo
282. Sentir nostalgia
283. Quedarse maravillado

### Saludos

284. Saludar con la mano ✓
285. Saludar con las dos ✓
286. Saludar de lejos ✓
287. Dar la mano ✓
288. Chocar la mano ✓
289. Chocar el puño ✓
290. Hacer saludo militar ✓
291. Hacer una reverencia ✓
292. Saludar con las palmas juntas ✓
293. Levantar el pulgar ✓
294. Saludar con la cabeza
295. Saludar con beso en la mejilla
296. Presentar a dos personas
297. Presentarse
298. Quitarse el sombrero al saludar
299. Despedirse
300. Voltear a despedirse otra vez
301. Dar la bienvenida con los brazos abiertos

### Cariño y compañía

302. Abrazar ✓
303. Poner el brazo sobre el hombro ✓
304. Tocar el hombro ✓
305. Mandar un beso ✓
306. Hacer un corazón con las manos ✓
307. Poner la mano en el corazón ✓
308. Abrazar por la espalda
309. Abrazo en grupo
310. Dar una palmada en la espalda
311. Dar un beso en la frente
312. Tomarse de las manos sentados
313. Ofrecer el brazo
314. Ayudar a alguien a levantarse
315. Consolar
316. Entregar un regalo
317. Abrir un regalo
318. Dar flores
319. Pedir matrimonio
320. Poner un anillo
321. Compartir una cobija
322. Compartir un paraguas
323. Hacer cosquillas
324. Acariciar un perro o un gato

### Arreglarse

325. Acomodarse el pelo ✓
326. Acomodarse la manga ✓
327. Ajustarse el cuello de la ropa ✓
328. Sacudirse la ropa ✓
329. Quitarse la arena ✓
330. Amarrarse la sandalia ✓
331. Limpiarse los lentes ✓
332. Verse las uñas ✓
333. Recogerse el pelo
334. Soltarse el pelo
335. Ponerse los lentes
336. Quitarse los lentes
337. Subirse los lentes a la cabeza
338. Ponerse el sombrero
339. Detener el sombrero con el viento
340. Ponerse un saco
341. Quitarse el saco
342. Arremangarse
343. Abrocharse un botón
344. Subir un cierre
345. Ponerse una bata
346. Ponerse los zapatos
347. Quitarse los zapatos
348. Acomodarse la corbata
349. Ponerse los aretes
350. Ponerse un collar
351. Ponerse el reloj
352. Pintarse los labios
353. Ponerse perfume
354. Ponerse bloqueador
355. Pedir ayuda con el bloqueador en la espalda
356. Verse en el espejo
357. Amarrarse un pareo

### Baño y aseo

358. Lavarse las manos
359. Secarse las manos
360. Lavarse la cara
361. Lavarse los dientes
362. Enjuagarse la boca
363. Rasurarse
364. Peinarse
365. Usar la secadora
366. Abrir la regadera
367. Ajustar la temperatura
368. Enjuagarse en la regadera exterior
369. Lavarse el pelo
370. Secarse con la toalla
371. Envolverse el pelo en la toalla
372. Meterse a la tina
373. Ponerse crema

### Aliviar el cuerpo

374. Rascarse la nuca ✓
375. Tallarse los ojos ✓
376. Secarse la frente ✓
377. Abanicarse ✓
378. Taparse el sol ✓
379. Sobarse el brazo ✓
380. Sobarse la panza ✓
381. Estirarse ✓
382. Estirar la pierna ✓
383. Sobarse la espalda
384. Darse masaje en las sienes
385. Espantar un mosco
386. Rascarse un brazo
387. Cojear
388. Marearse
389. Tomar una pastilla
390. Ponerse un curita

### Comer

391. Comer en la mesa ✓
392. Comer sentado en el suelo ✓
393. Probar algo ✓
394. Disfrutar un olor rico ✓
395. Hacer el beso del chef ✓
396. Asar un malvavisco ✓
397. Usar tenedor y cuchillo
398. Usar cuchara
399. Usar palillos
400. Comer con las manos
401. Morder una fruta
402. Pelar una fruta
403. Arrancar una fruta del árbol
404. Masticar
405. Limpiarse con la servilleta
406. Poner la servilleta en las piernas
407. Untar pan
408. Echar sal
409. Exprimir un limón
410. Partir un postre
411. Compartir un bocado
412. Comer un helado antes de que se derrita
413. Enchilarse
414. Leer la carta
415. Pedir al mesero
416. Quedar satisfecho

### Beber

417. Beber ✓
418. Tomar café ✓
419. Revolver la taza ✓
420. Traer una copa ✓
421. Traer un vaso ✓
422. Levantar el vaso ✓
423. Brindar con otro ✓
424. Brindar en grupo ✓
425. Beber con popote
426. Oler el vino
427. Girar la copa
428. Destapar una botella
429. Descorchar champaña
430. Servirse agua
431. Beber de un coco
432. Dejar el vaso en la mesa
433. Soplarle al café

### Teléfono y objetos

434. Ver el celular ✓
435. Escribir en el celular ✓
436. Hablar por teléfono ✓
437. Tomar foto con el celular ✓
438. Tomar foto con cámara ✓
439. Tomarse una selfie ✓
440. Ver el reloj ✓
441. Leer ✓
442. Pasar la hoja ✓
443. Tomar notas ✓
444. Usar binoculares ✓
445. Ver por el telescopio ✓
446. Buscar en su bolsa ✓
447. Oler una flor ✓
448. Recoger algo del suelo ✓
449. Juntar conchas ✓
450. Hacer una videollamada
451. Posar para una foto
452. Mostrarle la pantalla a otro
453. Usar audífonos
454. Escribir en computadora
455. Escribir una postal
456. Firmar
457. Pagar con tarjeta
458. Abrir una sombrilla
459. Cerrar una sombrilla
460. Usar un abanico
461. Prender una vela
462. Apagar una vela
463. Cargar una bolsa
464. Ponerse una mochila
465. Jalar una maleta
466. Cargar algo pesado entre dos
467. Pasarle un objeto a otro
468. Dejar un objeto en su lugar
469. Extender una toalla en la arena
470. Doblar una toalla

### Usar los espacios

471. Abrir una puerta
472. Detener la puerta a otro
473. Cerrar una puerta
474. Tocar la puerta
475. Usar la tarjeta del cuarto
476. Abrir un cajón
477. Buscar en un cajón
478. Abrir el refrigerador
479. Prender la luz
480. Apagar la luz
481. Abrir las cortinas
482. Cerrar las cortinas
483. Abrir un ventanal
484. Apretar el botón del elevador
485. Asomarse ✓
486. Contemplar el mar ✓
487. Ver un cuadro de cerca
488. Rodear una escultura
489. Registrarse en recepción
490. Subirse a un carrito de golf
491. Manejar un carrito de golf
492. Subir a un yate
493. Bajar de un yate
494. Timonear

### Agua y playa

495. Nadar de crol (hoy tu personaje ya nada, los habitantes no)
496. Nadar de pecho
497. Nadar de espalda
498. Flotar boca arriba
499. Mantenerse a flote
500. Entrar al mar poco a poco
501. Probar el agua con el pie
502. Echarse un clavado
503. Aventarse de bomba
504. Salir por la escalera de la alberca
505. Salpicar a otro
506. Brincar las olas
507. Sacudirse el agua
508. Ponerse el visor
509. Ponerse las aletas
510. Nadar con snorkel
511. Bucear
512. Hacer señas de buceo
513. Remar ✓
514. Remar de pie en una tabla
515. Surfear
516. Pescar
517. Jugar con la arena
518. Hacer un castillo ✓
519. Enterrar los pies en la arena

### Música y baile

520. Tararear ✓
521. Cantar ✓
522. Chiflar ✓
523. Tocar la guitarra ✓
524. Bailar poquito ✓
525. Bailar moviendo los brazos ✓
526. Bailar con palmas ✓
527. Bailar salsa ✓
528. Bailar cumbia ✓
529. Bailar en pareja guiando ✓
530. Bailar en pareja siguiendo ✓
531. Bailar como DJ ✓
532. Usar el audífono de DJ ✓
533. Dar una vuelta a la pareja
534. Bailar un vals lento
535. Bailar bachata
536. Sacar a bailar a alguien
537. Cantar con micrófono
538. Tocar el piano
539. Tocar tambores
540. Tocar maracas
541. Dirigir la orquesta en broma

### Juegos y deporte

542. Ponerse en posición de juego ✓
543. Recibir el balón ✓
544. Colocar el balón ✓
545. Rematar ✓
546. Lanzar el disco ✓
547. Atrapar ✓
548. Jugar ajedrez gigante ✓
549. Pensar la jugada ✓
550. Poner una ficha de dominó ✓
551. Jugar cartas ✓
552. Pintar ✓
553. Hacer un picnic ✓
554. Ver las estrellas ✓
555. Barajar las cartas
556. Tirar los dados
557. Jugar tenis
558. Jugar pádel
559. Patear un balón
560. Jugar golf
561. Andar en bicicleta
562. Hacer lagartijas
563. Hacer abdominales
564. Levantar pesas
565. Correr en caminadora

### Yoga y calma

566. Montaña ✓
567. Árbol ✓
568. Guerrero ✓
569. Triángulo ✓
570. Silla ✓
571. Media luna ✓
572. Meditar ✓
573. Perro boca abajo
574. Cobra
575. Postura del niño
576. Enrollar el tapete

### Trabajo del personal

577. Llevar la charola y servir ✓
578. Poner la mesa y los vasos ✓
579. Limpiar mesa, barra y agua ✓
580. Secar copas y pulir ✓
581. Agitar la coctelera ✓
582. Cortar en la cocina ✓
583. Barrer ✓
584. Tender la cama ✓
585. Llevar toallas y maletas ✓
586. Hablar por radio ✓
587. Regar, podar y sembrar ✓
588. Jalar un cabo ✓
589. Tomar la orden
590. Recoger platos vacíos
591. Encender una estufa y saltear
592. Decorar un platillo
593. Trapear
594. Empujar un carrito de servicio
595. Dar un masaje de espalda en el spa
596. Cuidar la alberca como salvavidas
597. Manejar una lancha
598. Reparar una máquina
599. Prender las antorchas al anochecer
600. Dar un recorrido como guía

### Suave, intermedio y agitado

601. Sonreír apenas
602. Sonreír abiertamente
603. Sonreír de oreja a oreja
604. Reír por la nariz
605. Reír moviendo los hombros
606. Reír doblándose
607. Asentir despacio
608. Asentir convencido
609. Asentir con entusiasmo
610. Negar con suavidad
611. Negar firme
612. Negar rotundamente
613. Saludar con dos dedos
614. Saludar con el brazo a media altura
615. Saludar agitando todo el brazo
616. Aplaudir con cortesía
617. Aplaudir con gusto
618. Aplaudir con los brazos en alto
619. Abrazar ligero
620. Abrazar cálido
621. Abrazar fuerte, levantando al otro
622. Dar la mano con delicadeza
623. Dar la mano con firmeza
624. Dar la mano sacudiéndola mucho
625. Chocar la mano despacito
626. Chocar la mano con ganas
627. Chocar la mano brincando
628. Explicar con las manos quietas
629. Explicar con las manos abiertas
630. Explicar manoteando
631. Señalar con la barbilla
632. Señalar con la mano abierta
633. Señalar con todo el brazo e insistiendo
634. Suspirar bajito
635. Suspirar profundo
636. Suspirar dejando caer los hombros
637. Sorprenderse levantando las cejas
638. Sorprenderse abriendo la boca
639. Sorprenderse dando un paso atrás
640. Molestarse en silencio
641. Molestarse cruzando los brazos
642. Molestarse levantando las manos
643. Impacientarse viendo el reloj
644. Impacientarse moviendo el pie
645. Impacientarse caminando de un lado a otro
646. Entristecerse bajando la mirada
647. Entristecerse encorvándose
648. Entristecerse sollozando
649. Asustarse con un sobresalto
650. Asustarse llevándose las manos al pecho
651. Asustarse y salir corriendo
652. Celebrar apretando el puño
653. Celebrar con los brazos arriba
654. Celebrar brincando y gritando
655. Bailar moviendo sólo los hombros
656. Bailar con todo el cuerpo
657. Bailar con vueltas y brincos
658. Cantar en voz baja
659. Cantar con sentimiento
660. Cantar a todo pulmón
661. Brindar levantando apenas la copa
662. Brindar chocando la copa
663. Brindar de pie y en voz alta
664. Beber un sorbito
665. Beber un trago normal
666. Beberse todo de un jalón
667. Comer a bocados chicos
668. Comer con apetito
669. Comer con muchas ganas
670. Estirarse sentado
671. Estirarse de pie
672. Estirarse de puntitas con los brazos arriba
673. Bostezar con la boca cerrada
674. Bostezar tapándose
675. Bostezar con todo y estirón
676. Abanicarse despacio
677. Abanicarse con ritmo
678. Abanicarse desesperado de calor
679. Temblar un poco
680. Temblar abrazándose
681. Temblar castañeteando los dientes
682. Rascarse con un dedo
683. Rascarse con la mano
684. Rascarse con urgencia
685. Acomodarse un mechón
686. Pasarse la mano por el pelo
687. Alborotarse el pelo
688. Sentarse con cuidado
689. Sentarse normal
690. Dejarse caer en el sillón
691. Levantarse despacio
692. Levantarse con impulso
693. Levantarse de un brinco
694. Voltear sólo los ojos
695. Voltear la cabeza
696. Voltear todo el cuerpo de golpe
697. Trotar suave
698. Correr parejo
699. Correr esquivando gente
700. Nadar relajado
701. Nadar parejo
702. Nadar en carrera
703. Pensar viendo al piso
704. Pensar con la mano en la barbilla
705. Pensar caminando en círculos
706. Dudar ladeando la cabeza
707. Dudar haciendo una mueca
708. Dudar yendo y viniendo
709. Tocar la guitarra suave
710. Tocar la guitarra con ritmo
711. Tocar la guitarra con energía
712. Barrer con calma
713. Barrer a buen paso
714. Barrer con prisa
715. Tocar la puerta con un nudillo
716. Tocar la puerta tres veces
717. Tocar la puerta con insistencia
718. Despedirse con la mirada
719. Despedirse con la mano
720. Despedirse con muchos abrazos

### Maneras de caminar

721. Caminar paseando sin rumbo
722. Caminar con elegancia
723. Caminar con mucha seguridad
724. Caminar con timidez
725. Caminar cansado
726. Caminar contento, casi brincando
727. Caminar enojado
728. Caminar enamorado
729. Caminar distraído viendo el celular
730. Caminar leyendo un mapa
731. Caminar como persona mayor
732. Caminar con dolor de pies
733. Caminar con las chanclas sueltas
734. Caminar con vestido largo, levantándolo un poco
735. Caminar con las manos llenas
736. Caminar con una copa sin tirarla
737. Caminar esquivando charcos
738. Caminar contra el viento
739. Caminar en la oscuridad con cuidado
740. Caminar alumbrando con una linterna
741. Caminar platicando de lado con otro
742. Caminar al paso del otro
743. Caminar adelante y esperar al otro
744. Alcanzar a alguien que va adelante
745. Caminar de espaldas platicando
746. Caminar por la orilla dejando huella
747. Caminar haciendo equilibrio en una barda
748. Caminar recién despierto
749. Caminar mojado, saliendo de la alberca
750. Caminar en marcha rápida como ejercicio

### Maneras de sentarse y de estar

751. Sentarse muy derecho
752. Sentarse desparramado
753. Sentarse sobre una pierna
754. Sentarse al revés en la silla
755. Sentarse en el brazo del sillón
756. Sentarse en un escalón
757. Sentarse espalda con espalda
758. Sentarse en la orilla de un muelle
759. Cruzar los tobillos
760. Mover la rodilla con nervios
761. Subir el tobillo a la rodilla
762. Estirar las piernas bajo la mesa
763. Echar el brazo sobre el respaldo
764. Balancear la silla hacia atrás
765. Acercar la silla a la mesa
766. Hacer lugar para que otro se siente
767. Recargarse de hombro en un marco
768. Recargarse subiendo un pie a la pared
769. Pararse con las piernas abiertas y firme
770. Quedarse quieto escuchando un sonido

### Matices de la cara

771. Media sonrisa pícara
772. Sonrisa nerviosa
773. Sonrisa triste
774. Sonrisa que se va apagando
775. Sonrisa contenida de orgullo
776. Mirada coqueta y respetuosa
777. Mirada de complicidad
778. Mirada retadora de juego
779. Mirada de «te lo dije»
780. Mirada de súplica
781. Mirada soñadora
782. Mirada de sospecha
783. Ojos llorosos sin llorar
784. Ojos cansados
785. Parpadear rápido de sorpresa
786. Parpadear lento de sueño
787. Levantar las cejas dos veces en broma
788. Juntar las cejas de preocupación
789. Mueca de dolor
790. Mueca por algo ácido
791. Mueca por algo muy frío
792. Cara de «está delicioso»
793. Cara de «me pasé de picante»
794. Cara de foto
795. Cara de niño travieso
796. Cara de alivio
797. Cara de no entender
798. Cara de acordarse de alguien
799. Cachetes llenos de comida
800. Silbar juntando los labios

### Manos finas

801. Sostener la copa por el tallo
802. Sostener una taza con las dos manos
803. Pasar el dedo por la orilla de la copa
804. Tomar algo con dos dedos
805. Sacudir las migajas
806. Doblar la servilleta
807. Alisar el mantel
808. Quitar una pelusa de la ropa de otro
809. Acomodarle el cuello a otro
810. Acomodarle el pelo a otro
811. Abrochar una pulsera a otro
812. Tocar un collar mientras habla
813. Dar vueltas a una llave
814. Lanzar una moneda y cacharla
815. Girar una pluma entre los dedos
816. Dibujar en la arena con el dedo
817. Dejar caer arena entre los dedos
818. Rozar las plantas al pasar
819. Tocar el agua con la punta de los dedos
820. Deslizar la mano por el barandal
821. Atrapar algo que se cae de la mesa
822. Abrir un frasco apretado
823. Desenvolver un dulce
824. Amarrar un nudo
825. Desatar un nudo
826. Prender un cerillo
827. Calentarse las manos en la fogata
828. Contar billetes
829. Hacer sombra con las manos
830. Hacer un marco con los dedos para imaginar una foto

### Entre varias personas

831. Hacer rueda para platicar
832. Abrir el círculo a quien llega
833. Reírse todos al mismo tiempo
834. Pasarse un plato entre todos
835. Brindar por alguien que cumple años
836. Cantar las mañanitas
837. Soplar las velas del pastel
838. Repartir el pastel
839. Posar todos para una foto
840. Pedirle a alguien que tome la foto
841. Hacer una ola con los brazos
842. Bailar en rueda
843. Hacer fila de baile
844. Competir a las vencidas
845. Echar un volado
846. Jugar piedra, papel o tijera
847. Adivinar con mímica
848. Contar una historia de miedo en la fogata
849. Cuchichear entre dos
850. Hacerle una seña secreta a un amigo
851. Buscar a alguien entre la gente
852. Reencontrarse después de mucho tiempo
853. Ayudar a cargar
854. Cuidar las cosas de otro
855. Sostener la mano al bajar de la lancha
856. Consultar juntos un mapa
857. Decidir a dónde ir
858. Discutir en broma
859. Hacer las paces
860. Despedir a los que zarpan

### Clima y hora del día

861. Saludar al sol al amanecer
862. Correr a cubrirse de la lluvia
863. Sacar la mano para sentir si llueve
864. Disfrutar la lluvia con los brazos abiertos
865. Exprimirse la ropa
866. Sacudir un paraguas
867. Detenerse la falda con el viento
868. Quitarse el pelo de la cara por el viento
869. Buscar la sombra
870. Brincar por la arena caliente
871. Ponerse hielo en el cuello
872. Ponerse un chal al anochecer
873. Señalar una estrella fugaz
874. Pedir un deseo
875. Contar las estrellas
876. Admirar la luna
877. Aplaudirle al atardecer
878. Sobresaltarse con un trueno
879. Contar los segundos tras un relámpago
880. Limpiar los lentes empañados
881. Desperezarse en el balcón
882. Tomar el primer café viendo el mar
883. Hacer siesta con el sombrero en la cara
884. Prender una linterna
885. Volver a casa con los zapatos en la mano

### Comer y beber con más detalle

886. Picar aceitunas
887. Abrir un ostión
888. Quebrar una pata de cangrejo
889. Pelar un camarón
890. Mojar el pan en la salsa
891. Armar un taco
892. Servir salsa con cuidado
893. Enrollar pasta en el tenedor
894. Partir la carne
895. Quitar las espinas al pescado
896. Romper la costra de un postre
897. Lamer la cuchara
898. Chuparse los dedos
899. Limpiarse la espuma del labio
900. Robarle una papa a otro
901. Ofrecer probar de su plato
902. Rechazar más comida con la mano
903. Pedir otra ronda
904. Pedir la cuenta
905. Tomar la foto del platillo
906. Morder un hielo
907. Comerse el adorno de la bebida
908. Sacar una semilla de la boca
909. Felicitar al chef
910. Dormitar después de comer

### Naturaleza y animales

911. Quedarse quieto para no asustar un ave
912. Dejar que una mariposa se pose en la mano
913. Seguir con el dedo a un colibrí
914. Dar de comer a los peces
915. Ver un cangrejo y brincar
916. Seguir huellas en la arena
917. Señalar una tortuga
918. Ver delfines desde la orilla
919. Imitar el canto de un ave
920. Escuchar a un búho
921. Lanzar piedras para que reboten en el agua
922. Ponerse una concha en el oído
923. Abrazar un árbol
924. Trepar a un árbol
925. Recostarse en el pasto
926. Buscar formas en las nubes
927. Ponerse una flor en el pelo
928. Hacer una corona de flores
929. Apartar ramas para pasar
930. Cruzar un arroyo por las piedras
931. Beber agua de la cantimplora
932. Agacharse a ver un insecto
933. Lanzarle la pelota a un perro
934. Acompañar una tortuguita al mar
935. Plantar un árbol

### Agua, deporte y aventura

936. Bucear hacia el fondo
937. Subir a la superficie a respirar
938. Vaciar el visor
939. Dar la señal de «todo bien» bajo el agua
940. Jugar luchitas en la alberca
941. Flotar en un inflable
942. Subirse a un inflable y caerse
943. Hacer carreras en la alberca
944. Jugar voleibol en el agua
945. Montar una moto acuática
946. Hacer esquí acuático
947. Volar con vela y tabla
948. Lanzar la caña de pescar
949. Pelear con un pez
950. Mostrar el pez y devolverlo
951. Subir la vela de un velero
952. Hacer contrapeso en el velero
953. Remar en pareja al mismo ritmo
954. Tirarse por una tirolesa
955. Escalar con cuerda
956. Lanzar un balón de baloncesto
957. Dominar un balón
958. Hacer una rueda de carro
959. Pararse de manos
960. Chocar las palmas al terminar el partido

### Personal con más oficio

961. Presentar el platillo
962. Presentar la botella
963. Servir vino con una mano atrás
964. Rellenar el agua sin interrumpir
965. Recoger una servilleta caída
966. Acomodar un cubierto milimétricamente
967. Alinear las sillas
968. Encender una vela en la mesa
969. Flamear un platillo
970. Amasar
971. Emplatar con pinzas
972. Probar la sazón
973. Tocar la campana de la cocina
974. Doblar una toalla en forma de cisne
975. Abrir una sombrilla de playa y clavarla
976. Pasar lista al equipo
977. Dar instrucciones por señas
978. Lanzar un salvavidas
979. Amarrar un yate al muelle
980. Dar primeros auxilios

### Cosas que nos hacen humanos

981. Olvidar a qué iba
982. Regresar por algo olvidado
983. Buscar los lentes que trae puestos
984. Saludar a quien no lo saludaba a él y disimular
985. Chocar con alguien y disculparse
986. Hacerse los dos al mismo lado al cruzarse
987. Empujar una puerta que se jala
988. Tirar un poco de bebida
989. Limpiarse una mancha
990. Pisar algo mojado y sacudir el pie
991. Dejar caer el celular y revisarlo
992. Verse en el reflejo de un vidrio
993. Tararear pensando que nadie oye
994. Hablar solo
995. Ensayar lo que va a decir
996. Meter la panza para la foto
997. Hacerse el dormido
998. Contener el estornudo
999. Quedarse viendo la fogata sin pensar
1000. Sonreír solo al acordarse de algo

### Llegar a la isla

1001. Bajar la escalerilla del avión
1002. Detenerse arriba de la escalerilla a ver la isla
1003. Sentir el calor al salir y soltar el aire
1004. Buscar su nombre en un letrero de bienvenida
1005. Recibir un brazalete de bienvenida en la muñeca
1006. Tomar una toallita fría y pasársela por la nuca
1007. Aceptar la bebida de bienvenida
1008. Entregar su equipaje al botones
1009. Contar las maletas para ver que estén todas
1010. Subirse al transporte y recorrerse en el asiento
1011. Abrocharse el cinturón
1012. Ir viendo el paisaje con el codo en la ventana
1013. Asomarse entre los asientos para preguntar cuánto falta
1014. Entrar al lobby y levantar la vista al techo
1015. Tocar el timbre del mostrador
1016. Entregar una identificación
1017. Llenar una ficha de registro
1018. Recibir la llave y guardársela
1019. Preguntar el horario del desayuno
1020. Escuchar la explicación siguiendo el mapa con el dedo
1021. Esperar en un sillón con las maletas al lado
1022. Dar propina con discreción
1023. Seguir al botones platicando
1024. Leer los letreros para ubicarse
1025. Entregar la llave al irse y dar las gracias

### Descubrir el cuarto

1026. Entrar primero y quedarse viendo el cuarto
1027. Recorrer el cuarto tocando los muebles
1028. Ir directo al balcón a ver la vista
1029. Llamar al otro para que vea algo
1030. Aventarse de espaldas a la cama
1031. Probar el colchón con la mano
1032. Leer la tarjeta de bienvenida escrita a mano
1033. Comerse el chocolate de la almohada
1034. Oler las flores del florero
1035. Hojear la guía del huésped
1036. Poner la maleta en el portaequipaje
1037. Abrir la maleta y sacar la ropa
1038. Conectar el cargador junto a la cama
1039. Guardar cosas en la caja fuerte
1040. Teclear la clave de la caja fuerte
1041. Subir o bajar el termostato
1042. Prender la televisión con el control
1043. Cambiar de canal sin decidirse
1044. Subirle a la música de la bocina
1045. Revisar qué hay en el minibar
1046. Colgar el letrero de no molestar
1047. Ver por la mirilla antes de abrir
1048. Hablar a recepción por el teléfono del cuarto
1049. Revisar que no se quede nada antes de irse
1050. Cerrar la maleta sentándose encima

### La cama y la noche en el cuarto

1051. Quitar los cojines de la cama
1052. Destender una esquina para meterse
1053. Meterse a la cama acomodando los pies
1054. Leer en la cama con la espalda en la cabecera
1055. Marcar la página con el separador
1056. Dejar los lentes en el buró
1057. Estirar el brazo para apagar la lámpara
1058. Darle cuerda a la cajita de música
1059. Poner la alarma
1060. Decir buenas noches desde la puerta
1061. Destaparse un pie por calor
1062. Jalarle la cobija al otro
1063. Voltear la almohada al lado fresco
1064. Taparse la cabeza con la almohada
1065. Quedarse viendo el techo sin sueño
1066. Levantarse por agua a oscuras
1067. Caminar tentando la pared
1068. Ponerse las pantuflas
1069. Quedarse cinco minutos más en la cama
1070. Buscar las pantuflas con el pie
1071. Tallarse la cara con las dos manos
1072. Desayunar en la cama con la charola en las piernas
1073. Pelear con almohadas
1074. Tender la cama a medias
1075. Acurrucarse con una manta en el sillón

### La ropa y arreglarse para salir

1076. Pasar los ganchos buscando qué ponerse
1077. Ponerse una prenda enfrente para ver si le queda
1078. Preguntar «¿ésta o ésta?» con una en cada mano
1079. Descolgar una camisa del gancho
1080. Colgar un vestido
1081. Meter los brazos en las mangas
1082. Fajarse la camisa
1083. Subirse el cierre de la espalda con ayuda
1084. Ajustarse el cinturón un hoyo más
1085. Ponerse mancuernillas
1086. Hacer el nudo de un moño de gala
1087. Ponerse calcetines sentado en la cama
1088. Usar el calzador
1089. Amarrarse las agujetas
1090. Dar una vuelta para que lo vean
1091. Alisarse el vestido antes de sentarse
1092. Echarse un suéter sobre los hombros
1093. Anudarse el suéter a la cintura
1094. Ponerse un pañuelo en el cuello
1095. Probarse un sombrero frente al espejo
1096. Planchar una camisa
1097. Bolear los zapatos
1098. Pasar el cepillo por el saco
1099. Oler una prenda para ver si está limpia
1100. Decir «ya casi estoy» terminando de arreglarse

### En el baño

1101. Probar el agua con la mano antes de entrar
1102. Llenar la tina y echarle sales
1103. Acomodar el puente de la tina con un libro
1104. Recargar la cabeza en la orilla de la tina
1105. Jugar con la espuma
1106. Exprimir la esponja
1107. Alcanzar la toalla del toallero
1108. Limpiar el espejo empañado con la mano
1109. Acercarse al espejo de aumento
1110. Ponerse rímel con la boca entreabierta
1111. Depilarse una ceja
1112. Ponerse una mascarilla y esperar
1113. Hacer gárgaras
1114. Usar hilo dental
1115. Destapar la pasta y ponerla en el cepillo
1116. Tomar un pañuelo de la caja
1117. Cortarse una uña
1118. Limarse las uñas
1119. Desenredarse el pelo mojado
1120. Hacerse una trenza
1121. Ponerse gel y acomodarse el peinado
1122. Recortarse la barba
1123. Pesarse en la báscula
1124. Colgar la toalla mojada
1125. Amarrarse la bata

### El desayuno y la mañana

1126. Recorrer el bufé con el plato en la mano
1127. Destapar una charola para ver qué hay
1128. Servirse con las pinzas
1129. Pedir los huevos a su gusto
1130. Romper la yema con el pan
1131. Ponerle miel a los hot cakes
1132. Escoger la fruta más madura
1133. Partir una papaya y sacarle las semillas
1134. Exprimir naranjas
1135. Rellenar su propia taza
1136. Llevar tres platos a la vez y caminar despacito
1137. Buscar mesa con la vista
1138. Apartar una mesa con el sombrero
1139. Leer las noticias mientras desayuna
1140. Planear el día señalando el mapa
1141. Envolver un pan en la servilleta para después
1142. Saludar con la boca llena y taparse
1143. Volver a servirse
1144. Quitarle la cáscara a un huevo cocido
1145. Espolvorear canela
1146. Escoger pan dulce con duda
1147. Sopear el pan en el café
1148. Limpiarle la boca a un niño
1149. Cortarle la comida a un niño
1150. Agradecer al mesero con la mirada

### En el restaurante

1151. Decir a nombre de quién está la reservación
1152. Seguir al anfitrión hasta la mesa
1153. Pedir cambiar de mesa
1154. Colgar la bolsa en el banquito
1155. Acercar la vela para leer la carta
1156. Alejar la carta porque no ve de cerca
1157. Señalar un platillo en la carta
1158. Preguntar qué recomiendan
1159. Cerrar la carta ya decidido
1160. Hojear la carta de vinos
1161. Aprobar el vino con un gesto
1162. Esperar a que sirvan a todos para empezar
1163. Hacer lugar en la mesa para el plato
1164. Avisar que el plato está caliente y retirar la mano
1165. Moler pimienta
1166. Pasar la sal
1167. Pedir la salsa con señas
1168. Dejar los cubiertos juntos al terminar
1169. Intercambiar platos a la mitad
1170. Dar a probar con el tenedor en la boca del otro
1171. Levantar la mano para llamar al mesero
1172. Hacer la seña de la cuenta en el aire
1173. Pelear por pagar
1174. Revisar la cuenta
1175. Levantarse y empujar la silla a su lugar

### En el bar

1176. Acercar un banco a la barra
1177. Hacerse un espacio entre la gente de la barra
1178. Poner sal en el dorso de la mano
1179. Tomarse el tequila y morder el limón
1180. Hacer gesto por lo fuerte del trago
1181. Besar el mezcal a sorbitos
1182. Escarchar la orilla del vaso
1183. Meter la rodaja de limón en la botella
1184. Tomar cerveza de barril con espuma
1185. Quitarle la etiqueta a la botella
1186. Hacer sonar los hielos en el vaso
1187. Remover con el agitador
1188. Morder la cereza del coctel
1189. Quitar la sombrillita y ponérsela en la oreja
1190. Poner el vaso sobre el portavasos
1191. Pagarle una ronda a alguien
1192. Aceptar una copa que le mandan
1193. Rechazar un trago con amabilidad
1194. Ver al bartender hacer su bebida
1195. Pedir lo mismo que el de al lado señalándolo
1196. Cortar un puro
1197. Prender un puro y soltar el humo
1198. Tirar la ceniza en el cenicero
1199. Escoger la música
1200. Caminar con dos copas buscando a su pareja

### Café, té y postre

1201. Oler el café antes del primer trago
1202. Ponerle azúcar y contar las cucharadas
1203. Echar la leche despacio viendo cómo se mezcla
1204. Voltear el relojito de arena del té
1205. Sumergir la bolsita de té
1206. Servir té desde lo alto
1207. Sostener el platito debajo de la taza
1208. Calentarse las manos con la taza
1209. Mojar un churro en el chocolate
1210. Escoger un bombón de la cajita
1211. Partir un chocolate y dar la mitad
1212. Meter dos cucharas al mismo postre
1213. Pelearse la última cucharada
1214. Rascar el fondo del vaso
1215. Escoger el sabor del helado
1216. Lamer lo que escurre del cono
1217. Avisarle a otro que trae espuma en el labio
1218. Cerrar los ojos con el primer bocado
1219. Voltear la cuchara dentro de la boca
1220. Quemarse la lengua
1221. Tomarse un digestivo de un sorbo
1222. Echarle miel con la cucharita de madera
1223. Hacer un dibujo en la espuma del café
1224. Dejar la taza vacía en el platito
1225. Platicar girando la taza sin levantarla

### Cocinar en la villa y el asador

1226. Ponerse el mandil
1227. Amarrarle el mandil a otro
1228. Leer la receta con el dedo en el renglón
1229. Lavar la fruta en la tarja
1230. Picar cebolla y llorar
1231. Machacar la salsa en el molcajete
1232. Probar con la cuchara y ofrecerla a otro
1233. Tapar la olla
1234. Revolver un guiso
1235. Voltear una tortilla con los dedos
1236. Aplastar masa en la prensa
1237. Batir huevos
1238. Voltear un hot cake en el aire
1239. Sacar una charola del horno con el guante
1240. Prender el carbón
1241. Avivar el fuego con un cartón
1242. Voltear la carne con las pinzas
1243. Quitarse del humo del asador
1244. Revisar si la carne ya está
1245. Repartir la carne a todos
1246. Poner hielo en la hielera
1247. Buscar el destapador
1248. Lavar los platos
1249. Secar los platos y guardarlos
1250. Asomarse al refrigerador sin saber qué quiere

### En la alberca

1251. Escoger camastro
1252. Poner la toalla sobre el camastro
1253. Bajar el respaldo del camastro
1254. Pedir una toalla en la casa de la alberca
1255. Mover el camastro para seguir el sol
1256. Mojarse la nuca y los brazos antes de entrar
1257. Bajar los escalones de la alberca uno por uno
1258. Agarrarse de la orilla a platicar
1259. Recargar los brazos en la orilla viendo el mar
1260. Impulsarse con los pies desde la pared
1261. Cruzar la alberca por abajo
1262. Salir del agua y echarse el pelo atrás
1263. Entrar al agua con el visor puesto en la frente
1264. Sacarse el agua del oído brincando en un pie
1265. Exprimirse el pelo
1266. Impulsarse con los brazos para salir
1267. Dejar huellas mojadas en el piso
1268. Envolverse en la toalla tiritando
1269. Pedir algo de tomar desde el agua
1270. Llevar la bebida flotando sin mojarla
1271. Jugar a aguantar la respiración
1272. Cargar a un niño en los hombros dentro del agua
1273. Enseñar a flotar a alguien
1274. Leer con el libro tapando el sol
1275. Quedarse dormido con el libro en el pecho

### En la playa

1276. Quitarse las sandalias al llegar a la arena
1277. Llevar las sandalias en la mano
1278. Hacer un hoyo en la arena con el talón
1279. Correr hacia el mar de la mano
1280. Retroceder cuando llega la ola
1281. Dejar que la ola moje los tobillos
1282. Brincar por el agua fría
1283. Escribir un nombre en la arena
1284. Enterrar a un amigo en la arena
1285. Llenar una cubeta con agua de mar
1286. Adornar el castillo con conchas
1287. Jugar con palas y pelota
1288. Correr tras una pelota que se va al agua
1289. Clavar la tabla en la arena
1290. Encerar la tabla de surf
1291. Remar acostado en la tabla
1292. Pararse en la tabla y perder el equilibrio
1293. Ponerse el tubo de snorkel en la boca
1294. Caminar hacia atrás con las aletas puestas
1295. Sacudir la toalla de arena
1296. Sacarse arena del zapato
1297. Agacharse a ver una estrella de mar sin tocarla
1298. Partir un coco
1299. Colgarse la bolsa de playa al hombro
1300. Echarse una mano de arena mojada en los brazos

### La noche, la fogata y la azotea

1301. Acercar un tronco para sentarse
1302. Echar leña al fuego
1303. Mover las brasas con una vara
1304. Soplarle a la lumbre
1305. Clavar el malvavisco en la vara
1306. Apagar el malvavisco que se prendió
1307. Pasar los malvaviscos en ronda
1308. Taparse las piernas con una cobija
1309. Recargarse en el otro viendo el fuego
1310. Pedir una canción
1311. Llevar el ritmo golpeando el tronco
1312. Pasar la guitarra al siguiente
1313. Quitarle la ceniza del hombro a otro
1314. Dibujar una constelación con el dedo
1315. Acostarse en la arena a ver el cielo
1316. Alumbrar el camino con el celular
1317. Bajar la voz porque ya es tarde
1318. Bailar descalzo
1319. Quitarse los tacones a media fiesta
1320. Subir a la azotea a ver la luna
1321. Bailar pegados en la azotea sin música
1322. Tomarle foto a la luna y que no salga
1323. Buscar la llave a oscuras
1324. Despedirse tres veces sin irse
1325. Apagar la fogata con arena

### En el spa

1326. Entrar hablando bajito
1327. Dejar los zapatos en la entrada
1328. Leer la carta de rituales
1329. Oler aceites para escoger uno
1330. Meter los pies en agua con flores
1331. Acostarse boca abajo en la camilla
1332. Acomodar la cara en el hueco de la camilla
1333. Soltar los hombros al sentir las manos
1334. Recibir piedras tibias en la espalda
1335. Avisar que está muy fuerte la presión
1336. Quedarse dormido en el masaje
1337. Incorporarse despacio, medio mareado
1338. Tomar té después del masaje
1339. Escuchar el cuenco de bronce con los ojos cerrados
1340. Tocar el cuenco con el mazo
1341. Sentarse en el vapor
1342. Echarle agua a las piedras calientes
1343. Salir del vapor abanicándose
1344. Meterse al agua fría de golpe
1345. Ponerse rebanadas de pepino en los ojos
1346. Recostarse en el camastro de descanso
1347. Seguir la respiración de quien guía la clase
1348. Tocarse la punta de los pies
1349. Rodar la espalda en el tapete
1350. Agradecer al terminar la clase

### En la marina y los yates

1351. Caminar por el muelle viendo los barcos
1352. Leer el nombre del yate en la popa
1353. Dejar los zapatos en la canasta antes de subir
1354. Dar el paso largo del muelle a la cubierta
1355. Tomar la mano del capitán para subir
1356. Agarrarse del barandal cuando se mueve
1357. Equilibrarse con el vaivén
1358. Ponerse el chaleco salvavidas
1359. Ajustarle el chaleco a otro
1360. Sentarse en la proa con las piernas colgando
1361. Abrir los brazos en la proa
1362. Recostarse en los asoleaderos
1363. Mirar la estela desde la popa
1364. Sentir la brisa salada y lamerse los labios
1365. Marearse y ver al horizonte
1366. Bajar a los camarotes agachando la cabeza
1367. Asomarse por la ventana redonda
1368. Pedir permiso para tomar el timón
1369. Tocar la bocina del yate
1370. Hablar por la radio marina jugando
1371. Seguir la ruta en la carta náutica
1372. Bajar la escalerilla al agua
1373. Deslizarse al mar desde la plataforma del yate
1374. Soltar los cabos para zarpar
1375. Decir adiós a los del muelle

### La boutique y el arte

1376. Pasar la mano por la ropa doblada
1377. Buscar su talla
1378. Probarse unos lentes y modelarlos
1379. Preguntar el precio con los ojos
1380. Probarse un collar deteniéndolo en el cuello
1381. Abrirse la cortina del probador para enseñar
1382. Salir del probador y dar la vuelta
1383. Dudar entre dos regalos
1384. Oler una vela apagada
1385. Escoger una postal
1386. Recibir su compra en una bolsa
1387. Pedir que lo envuelvan para regalo
1388. Dar unos pasos atrás para ver el cuadro completo
1389. Leer la ficha de una obra
1390. Ladear la cabeza ante un cuadro abstracto
1391. Imitar la pose de una escultura
1392. Comentar una obra en voz baja
1393. Tomar foto sin flash
1394. Enderezar un cuadro chueco
1395. Tocar una escultura y retirar la mano
1396. Quedarse sentado frente a un cuadro
1397. Explicar una obra moviendo las manos
1398. Buscar la firma del pintor
1399. Hojear un libro de arte
1400. Girar un caracol buscando la luz

### Jardines, caminos y mirador

1401. Cargar varias frutas en la orilla de la camisa
1402. Limpiar la fruta en la camisa
1403. Pelar una mandarina y repartir los gajos
1404. Chupar un limón y hacer gesto
1405. Guardarse una fruta en la bolsa
1406. Esperar a que pase el carrito de servicio
1407. Preguntarle el camino a alguien
1408. Escoger entre dos caminos
1409. Descansar a media subida con las manos en las rodillas
1410. Sentarse en una piedra a recuperar el aire
1411. Contar los escalones subiendo
1412. Llegar arriba y levantar los brazos
1413. Asomarse al cráter con cuidado
1414. Agarrar del brazo al que se asoma
1415. Gritar para oír el eco
1416. Prestar los binoculares
1417. Buscar su cuarto desde el mirador
1418. Rociar agua a las orquídeas
1419. Quitarse una telaraña de la cara
1420. Sacudirse una hormiga
1421. Quitarse un insecto de encima brincando
1422. Espantar una abeja sin aspavientos
1423. Recoger una pluma
1424. Oler la tierra mojada
1425. Fotografiar una flor de muy cerca

### Con los demás

1426. Hacer una seña de «te hablo luego»
1427. Preguntar «¿todo bien?» con el pulgar
1428. Ofrecer un asiento
1429. Tocarle la espalda a alguien para pasar
1430. Dar un codazo de complicidad
1431. Taparle los ojos a alguien por detrás
1432. Asustar a un amigo por la espalda
1433. Empujar jugando
1434. Esconder algo detrás de la espalda
1435. Adivinar en qué mano está
1436. Hacer una promesa con el meñique
1437. Contar a tres para la foto
1438. Enseñar fotos viejas en el celular
1439. Limpiarle una lágrima a otro
1440. Echarle porras a alguien
1441. Dar un consejo con la mano en el hombro
1442. Escuchar llorar a un amigo y abrazarlo
1443. Pedir perdón con las manos juntas
1444. Devolver un favor con una palmadita
1445. Cargar a un niño dormido
1446. Dar vueltas a un niño en el aire
1447. Agacharse para hablar con un niño
1448. Cargar a caballito
1449. Empujar una silla de ruedas
1450. Ayudar a una persona mayor a bajar un escalón

### Con las manos ocupadas y entre un movimiento y otro

1451. Cambiarse la copa de mano para saludar
1452. Saludar con el codo por traer las manos llenas
1453. Detener algo bajo el brazo
1454. Detener la bolsa entre los pies
1455. Abrir la puerta con la cadera
1456. Cerrar un cajón con la rodilla
1457. Sostener el teléfono con el hombro
1458. Señalar con el vaso en la mano
1459. Taparse un oído para oír la llamada
1460. Contestar sin dejar de escribir
1461. Seguir masticando mientras escucha
1462. Reírse y taparse para no escupir
1463. Dejar una frase a medias al ver algo
1464. Girarse a contestar sin dejar de caminar
1465. Aflojar el paso para oír una plática
1466. Empezar a saludar y arrepentirse
1467. Sentarse viendo hacia atrás dónde queda la silla
1468. Apoyarse en los brazos del sillón para levantarse
1469. Alisarse la ropa al ponerse de pie
1470. Tocarse las bolsas para ver si trae todo
1471. Descansar el peso en la mesa con las dos manos
1472. Hacer malabares para no tirar nada
1473. Mantener la puerta abierta con el pie
1474. Cambiar la bolsa de hombro
1475. Quedarse a medio paso escuchando su nombre

### El personal y los que cuidan la isla

1476. Empujar el carro de ropa blanca
1477. Quitar las sábanas y hacerlas bola
1478. Extender la sábana en el aire
1479. Meter las esquinas bajo el colchón
1480. Esponjar una almohada
1481. Pasar el trapo por el espejo en círculos
1482. Reponer los jabones
1483. Tocar y anunciar «servicio al cuarto»
1484. Levantar la tapa del platillo frente al huésped
1485. Retirar un plato por la derecha
1486. Pulir los cubiertos a contraluz
1487. Sostener dos platos en un brazo
1488. Cantar la comanda en la cocina
1489. Contestar «¡va!» sin dejar de cocinar
1490. Limpiar la orilla del plato antes de que salga
1491. Afilar un cuchillo
1492. Pasar la red por la alberca
1493. Medir el agua de la alberca con tiras
1494. Rastrillar la arena al amanecer
1495. Doblar los camastros cuando llueve
1496. Revisar un manómetro y anotar
1497. Cerrar una válvula girando el volante
1498. Abrir un tablero eléctrico y revisar
1499. Cambiar un foco desde una escalera
1500. Entregar el turno y chocar la mano

### Llegar a la playa e instalarse

1501. Detenerse donde acaba el camino y empieza la arena
1502. Aspirar el olor a mar con los ojos cerrados
1503. Recorrer la playa con la vista para escoger lugar
1504. Señalar un lugar libre y preguntar «¿ahí?»
1505. Caminar cargado de cosas y pedir ayuda
1506. Cambiar de lugar porque está muy lejos del agua
1507. Soltar todo de golpe al llegar
1508. Tentar la arena con el pie para ver si quema
1509. Aplanar la arena con el pie antes de poner la toalla
1510. Volver a estirar una esquina que el viento dobló
1511. Poner una sandalia en cada esquina de la toalla
1512. Acomodar la bolsa de almohada
1513. Sacar todo de la bolsa buscando el bloqueador
1514. Esconder el celular dentro de un zapato
1515. Meter el reloj en la bolsa para que no se moje
1516. Colgar la ropa en la palapa
1517. Quedarse en traje de baño y acomodarse la playera encima
1518. Preguntarle al vecino si el lugar está ocupado
1519. Saludar a los de la sombrilla de al lado
1520. Encargar sus cosas con una seña
1521. Acercar la mesita al camastro
1522. Enterrar la base de una botella para que no se caiga
1523. Sentarse por fin y soltar un «ahhh»
1524. Ver el mar un rato sin decir nada

### Los pies en la arena

1525. Quitarse una sandalia apoyándose en alguien
1526. Dar saltitos de una sombra a otra
1527. Pararse sobre su propia toalla porque quema
1528. Mover los dedos dentro de la arena
1529. Empujar la arena con el talón al estar sentado
1530. Hacer un montoncito de arena con los pies
1531. Sentir cómo la ola le saca la arena bajo los pies
1532. Ver cómo se llenan de agua sus huellas
1533. Pisar las huellas de otro
1534. Caminar sobre los talones
1535. Dejar un camino de huellas en curva
1536. Arrastrar un pie para dibujar una raya
1537. Sacudirse un pie contra la otra pierna
1538. Enjuagarse los pies en la orilla y volvérselos a ensuciar
1539. Pisar una concha y levantar el pie de golpe
1540. Revisarse la planta del pie
1541. Quitarse una piedrita de entre los dedos
1542. Caminar en arena seca con esfuerzo
1543. Buscar la arena mojada porque es más firme
1544. Subir una duna resbalándose hacia atrás
1545. Bajar una duna a zancadas
1546. Quedarse con las sandalias atoradas en la arena mojada
1547. Medir su pie con el de otro en la arena
1548. Sentarse con las plantas de los pies juntas
1549. Enterrar los pies de otro mientras platican

### Jugar con la arena

1550. Llenar la mano de arena y dejarla caer en hilito
1551. Pasar arena de una mano a la otra
1552. Alisar la arena con el antebrazo
1553. Cavar un hoyo hasta encontrar agua
1554. Empacar arena mojada en la cubeta
1555. Voltear la cubeta y darle golpecitos
1556. Levantar la cubeta despacio aguantando la respiración
1557. Festejar que la torre salió entera
1558. Ver cómo se desmorona una torre y reírse
1559. Hacer torrecitas goteando arena aguada
1560. Abrir un foso alrededor del castillo
1561. Llevar agua en las manos y perderla en el camino
1562. Hacer un canal para que entre el mar
1563. Levantar un muro para detener la ola
1564. Correr a salvar el castillo de la ola
1565. Rendirse y dejar que se lo lleve el mar
1566. Hacer una puerta con el dedo
1567. Clavar una ramita como bandera
1568. Esculpir una tortuga de arena
1569. Esculpir una sirena de arena
1570. Dibujar un corazón con una vara
1571. Jugar gato en la arena
1572. Borrar lo escrito con la palma
1573. Hacer angelitos acostado en la arena

### En la orilla

1574. Caminar justo donde llega la espuma
1575. Adivinar hasta dónde va a llegar la ola
1576. Correr hacia atrás riéndose cuando la ola lo alcanza
1577. Subirse el pantalón para mojarse los pies
1578. Levantarse el vestido con una mano al llegar el agua
1579. Agacharse a tocar la espuma
1580. Tomar espuma y soplarla
1581. Patear el agua para salpicar
1582. Quedarse parado de frente al mar con los brazos cruzados
1583. Sentarse donde la ola apenas llega
1584. Acostarse en la orilla y dejar que el agua lo mueva
1585. Llevarse una sorpresa con una ola más grande
1586. Rescatar una sandalia que se lleva el mar
1587. Correr por la orilla levantando agua
1588. Caminar por la orilla del brazo de alguien
1589. Platicar parados con el agua en los tobillos
1590. Hundirse poco a poco sin mover los pies
1591. Lavar una concha en el agua
1592. Mojarse la cara con agua de mar
1593. Probar una gota de mar y hacer gesto
1594. Contar las olas
1595. Esperar la séptima ola
1596. Ver un barco pasar y saludarlo
1597. Quitarse un alga enredada en el tobillo

### Meterse al mar

1598. Decir «está helada» sin haberse metido
1599. Meterse hasta las rodillas y pensarlo
1600. Encoger la panza cuando el agua le llega a la cintura
1601. Levantar los brazos para no mojarlos
1602. Dar un paso y regresar dos
1603. Contar hasta tres y no aventarse
1604. Aventarse por fin y gritar
1605. Convencer a alguien de meterse
1606. Jalar a alguien de las dos manos hacia el agua
1607. Cargar a alguien para echarlo al mar
1608. Entrar corriendo hasta caerse
1609. Echarse de lado contra la ola
1610. Ponerse de espaldas para que la ola le pegue
1611. Pasar por debajo de la ola
1612. Saltar justo cuando llega la ola
1613. Perder el piso y volver a encontrarlo
1614. Sujetarse el traje de baño con la ola
1615. Escupir agua de mar
1616. Tantear el fondo con el pie antes de pisar
1617. Avisar que ahí ya está hondo
1618. Animar con la mano a los que se quedaron afuera
1619. Decir «ya metidos está riquísima»

### Dentro del mar

1620. Dejarse mecer con el agua al pecho
1621. Platicar en rueda flotando
1622. Mover los brazos en círculos para no hundirse
1623. Flotar con los oídos dentro del agua
1624. Nadar hacia una boya
1625. Agarrarse de la boya a descansar
1626. Dejarse llevar por una ola con los brazos al frente
1627. Llegar revolcado a la orilla
1628. Levantarse desorientado después de la revolcada
1629. Buscar algo que perdió en el agua
1630. Bajar a tocar el fondo y subir con arena en la mano
1631. Hacer una maroma bajo el agua
1632. Pararse de manos en el agua dejando las piernas afuera
1633. Pasar nadando entre las piernas de otro
1634. Subirse a los hombros de alguien
1635. Echar carreras hasta la boya
1636. Nadar de lado platicando
1637. Nadar de perrito
1638. Salpicarse la cara para refrescarse
1639. Sentir que algo le rozó el pie y brincar
1640. Ver sus propios pies en el agua clara
1641. Señalar un cardumen que pasa
1642. Mirar la playa desde adentro y buscar su sombrilla
1643. Hacer señas a la orilla de que está bien
1644. Quedarse viendo el horizonte con el agua al cuello

### Salir del agua y secarse

1645. Salir caminando pesado contra el agua que regresa
1646. Dejar que una ola lo empuje hacia afuera
1647. Dar la mano a otro para salir
1648. Exprimirse la camiseta puesta
1649. Escurrirse los brazos con las manos
1650. Sonarse el agua salada
1651. Ladear la cabeza para sacar el agua del oído
1652. Caminar con los brazos separados porque está mojado
1653. Buscar su toalla con los ojos llenos de agua
1654. Pedir que le avienten la toalla
1655. Cachar la toalla en el aire
1656. Secarse la cara primero
1657. Secarse la espalda jalando la toalla de lado a lado
1658. Secarse entre los dedos de los pies
1659. Amarrarse la toalla a la cintura
1660. Hacerse capa con la toalla
1661. Pararse al sol con los brazos abiertos para secarse
1662. Acostarse mojado y dejar su silueta en la toalla
1663. Salpicar a propósito a quien está seco
1664. Quejarse porque lo salpicaron
1665. Enjuagarse la sal en la regadera de la playa
1666. Lavarse un pie y luego el otro bajo la llave
1667. Ponerse la playera con el cuerpo todavía mojado
1668. Colgar el traje de baño a secar

### El sol y el bloqueador

1669. Destapar el bloqueador con los dientes
1670. Apretar el tubo casi vacío
1671. Echarse una raya de crema en el brazo
1672. Frotarse el bloqueador en las piernas
1673. Ponerse bloqueador en las orejas
1674. Ponerse puntitos en la cara y luego extenderlos
1675. Quedarse con una mancha blanca en la nariz
1676. Avisarle a otro que no se lo extendió bien
1677. Quitarse el pelo de la espalda para que le pongan crema
1678. Hacer una carita feliz de crema en la espalda de otro
1679. Respingar porque la crema está fría
1680. Echarse bloqueador en espray cerrando los ojos
1681. Limpiarse las manos grasosas en la toalla
1682. Quejarse de que le entró crema al ojo
1683. Ponerse bálsamo en los labios
1684. Levantarse el tirante para ver la marca del sol
1685. Comparar el bronceado poniendo los brazos juntos
1686. Tocarse un hombro quemado y hacer gesto
1687. Ponerse gel de sábila en los hombros
1688. Voltearse para asolearse parejo
1689. Medir el sol con la mano sobre el horizonte
1690. Echarse agua con un atomizador
1691. Moverse para no hacerle sombra a otro
1692. Pedirle a otro que se quite del sol

### La sombra y el camastro

1693. Meterse a la palapa agachando la cabeza
1694. Suspirar al llegar a la sombra
1695. Recorrer el camastro siguiendo la sombra
1696. Girar la sombrilla para tapar el sol
1697. Encajar la sombrilla dándole vueltas
1698. Revisar que la sombrilla esté firme
1699. Subir el respaldo un punto más
1700. Quedarse con el respaldo en la mano porque no atora
1701. Sentarse a caballo en el camastro
1702. Dejar colgar una mano hasta la arena
1703. Dibujar en la arena con esa mano sin ver
1704. Dormir con la boca abierta
1705. Despertar con las rayas de la toalla marcadas en la cara
1706. Despertar de golpe y ver si alguien lo vio
1707. Levantar los lentes para ver quién pasa
1708. Mover el pie al ritmo de la música
1709. Leer el mismo renglón tres veces y rendirse
1710. Usar el libro como techo
1711. Asomarse por detrás del libro
1712. Llamar al mesero levantando el banderín
1713. Quedarse en la cama balinesa viendo moverse la tela

### El viento de la playa

1714. Sujetar el sombrero con una mano al caminar
1715. Correr detrás del sombrero que se voló
1716. Escupir un pelo que se le metió a la boca
1717. Amarrarse el pelo con la liga de la muñeca
1718. Cerrar los ojos cuando el viento trae arena
1719. Darle la espalda a la ráfaga
1720. Limpiarse la arena del ojo
1721. Sostener el pareo que se infla
1722. Dejar volar el pareo como bandera
1723. Atrapar una servilleta que se vuela
1724. Poner un vaso encima de las servilletas
1725. Sujetar la sombrilla entre dos
1726. Perseguir un inflable que se lleva el viento
1727. Volar un papalote
1728. Soltarle hilo al papalote
1729. Correr para que suba el papalote
1730. Desenredar el hilo
1731. Abrir la camisa para que entre el aire
1732. Levantar la cara hacia el viento
1733. Hablar más fuerte porque el viento se lleva la voz
1734. Taparse la bebida para que no le entre arena
1735. Proteger la llama con las manos
1736. Encogerse de frío al nublarse
1737. Buscar algo con qué taparse al bajar el sol

### Comer y beber en la playa

1738. Abrir la hielera y meter la mano en el hielo
1739. Escoger la bebida más fría del fondo
1740. Pasarse la lata fría por la frente
1741. Quitarle el agua a la lata con la mano
1742. Limpiar la arena de la boca de la botella
1743. Descubrir arena en el sándwich
1744. Masticar arena y hacer gesto
1745. Partir una sandía y repartir rebanadas
1746. Comer sandía inclinado para no mancharse
1747. Escupir las semillas a ver quién llega más lejos
1748. Ponerle chile y limón al mango
1749. Morder un mango en flor
1750. Chuparse el jugo que corre por el brazo
1751. Lamer una paleta que se está derritiendo
1752. Perder un pedazo de paleta en la arena y lamentarse
1753. Pasar una bolsa de botanas de mano en mano
1754. Defender la comida de una gaviota
1755. Aventar un totopo al aire y cacharlo con la boca
1756. Comer pescado con los dedos
1757. Pedirle otro coco al mesero
1758. Raspar la pulpa del coco con la cuchara
1759. Meter el popote al agujero del coco
1760. Clavar el vaso en la arena

### Conchas, animales y tesoros

1761. Caminar con la cabeza baja buscando conchas
1762. Escarbar alrededor de una concha enterrada
1763. Descartar una concha rota
1764. Comparar dos conchas a contraluz
1765. Regalar la mejor concha
1766. Volver a dejar una concha donde estaba
1767. Encontrar un vidrio pulido por el mar
1768. Ver a través del vidrio pulido
1769. Recoger una rama de formas raras
1770. Usar la rama de bastón
1771. Descubrir un caracol que camina
1772. Esperar inmóvil a que salga el cangrejo de su hoyo
1773. Seguir a un cangrejo de lado imitándolo
1774. Dejar que un cangrejito camine por la mano
1775. Soltar al cangrejito con cuidado
1776. Rodear una medusa sin tocarla
1777. Avisar a otros que hay una medusa
1778. Ver correr a los pajaritos de la orilla
1779. Correr hacia las gaviotas para que vuelen
1780. Mirar a un pelícano echarse al mar
1781. Seguir el rastro de una tortuga
1782. Alejarse sin ruido de un nido de tortuga
1783. Levantar una basura y llevarla al bote
1784. Armar una fila de conchas por tamaño

### Pelota y juegos en la playa

1785. Marcar la cancha con el talón
1786. Escoger equipos señalando
1787. Quitarse la playera para distinguir los equipos
1788. Sacudir la pelota llena de arena
1789. Picar la pelota y ver que no rebota
1790. Lanzarse de clavado en la arena por el balón
1791. Levantarse lleno de arena y sonreír
1792. Discutir si cayó adentro o afuera
1793. Borrar y repintar la línea
1794. Pedir el pase levantando la mano
1795. Fallar y reírse de uno mismo
1796. Pedir tiempo con las manos
1797. Ir por el balón que se fue lejos
1798. Devolver un balón que cayó junto a él
1799. Meterse al juego de unos desconocidos
1800. Jugar a las raquetas contando los golpes
1801. Lucirse con un golpe por detrás
1802. Lanzar el disco de revés
1803. Correr tras el disco hasta el agua
1804. Jugar bolos en la arena
1805. Saltar a ver quién llega más lejos
1806. Jalar la cuerda entre dos equipos
1807. Echar una carrera hasta la palmera
1808. Jugar a las estatuas
1809. Tirarse agotado boca arriba al terminar

### Tablas, remos y kayak

1810. Cargar la tabla bajo el brazo
1811. Cargar la tabla sobre la cabeza
1812. Llevar la tabla entre dos
1813. Practicar el salto a la tabla en la arena
1814. Amarrarse la correa al tobillo
1815. Estudiar las olas antes de entrar
1816. Entrar al agua empujando la tabla
1817. Sentarse en la tabla a esperar la ola
1818. Girar la tabla hacia la playa
1819. Levantarse en la tabla con los brazos abiertos
1820. Doblar las rodillas para no caerse
1821. Caerse hacia atrás y salir riendo
1822. Jalar la tabla de la correa
1823. Volver a subirse a la tabla de panza
1824. Llegar a la orilla parado y bajarse caminando
1825. Hincarse en la tabla de remo antes de pararse
1826. Cambiar el remo de lado
1827. Remar sentado en la tabla con los pies en el agua
1828. Empujar el kayak para que flote
1829. Subirse al kayak sin voltearlo
1830. Remar cada quien para su lado y girar en círculos
1831. Chocar los remos y echarse la culpa
1832. Voltearse con todo y kayak
1833. Vaciar el kayak lleno de agua
1834. Arrastrar el kayak de regreso a la arena

### Ver debajo del agua

1835. Ajustarse la correa del visor en la nuca
1836. Despegarse el pelo del visor
1837. Echarle saliva al visor y enjuagarlo
1838. Morder la boquilla y probar a respirar
1839. Hablar con el tubo puesto y que no se entienda
1840. Sentarse en la orilla para ponerse las aletas
1841. Tropezarse con las aletas
1842. Meter sólo la cara al agua parado
1843. Flotar boca abajo viendo el fondo
1844. Patalear despacio con las aletas
1845. Respirar por el tubo haciendo ruido
1846. Soplar para sacar el agua del tubo
1847. Señalar un pez debajo del agua
1848. Llamar a otro tocándole el brazo bajo el agua
1849. Contar peces con los dedos
1850. Bajar de cabeza levantando las aletas
1851. Ver una raya que sale de la arena
1852. Quedarse quieto para que se acerquen los peces
1853. Soltar burbujas a propósito
1854. Hacer un aro de burbujas
1855. Subirse el visor a la frente para platicar
1856. Contar con las manos el tamaño del pez que vio
1857. Quitarse las aletas sentado en el agua
1858. Tener la marca del visor en la cara
1859. Ayudar a otro a ajustarse el visor

### Familia y niños en la playa

1860. Perseguir a un niño con el bloqueador en la mano
1861. Ponerle bloqueador a un niño que se retuerce
1862. Ponerle el gorro a un niño que se lo quita
1863. Inflar los flotadores a soplidos
1864. Marearse de tanto soplar
1865. Ponerle los flotadores en los brazos
1866. Levantar a un niño sobre la ola tomado de las manos
1867. Correr de la ola con un niño de cada mano
1868. Enseñar a un niño a brincar olas
1869. Meter los pies de un bebé en el agua por primera vez
1870. Sacudirle la arena a un niño
1871. Ponerle una toalla seca en los hombros a un niño
1872. Hacerle casita de sombra a un bebé
1873. Contar niños para ver que estén todos
1874. Llamar a comer con las manos en la boca
1875. Ver con orgullo el hoyo que hizo un niño
1876. Dejarse enterrar por los niños
1877. Salir de la arena rugiendo como monstruo
1878. Llevar la cubeta y las palas de todos
1879. Consolar a un niño por su castillo caído
1880. Cargar a un niño que ya no quiere caminar
1881. Peinar a una niña con el pelo mojado
1882. Darle agua a los niños por turnos
1883. Quedarse dormida la abuela en su silla

### En pareja y con amigos en la playa

1884. Tenderse uno junto al otro con las manos tocándose
1885. Usar la panza de otro de almohada
1886. Compartir un audífono cada quien
1887. Escribir dos iniciales en la arena
1888. Taparse los dos con la misma toalla
1889. Despertar a alguien con gotas de agua fría
1890. Ponerle hielo en la espalda a un amigo
1891. Echarle arena en la panza al que duerme
1892. Hacerse el ofendido y luego reírse
1893. Correr para vengarse
1894. Tomar a alguien de manos y pies y columpiarlo
1895. Hacer una pirámide humana
1896. Saltar todos al mismo tiempo al agua
1897. Entrar todos en fila tomados de la mano
1898. Enseñarle un paso de baile a otro en la arena
1899. Hacer yoga en pareja frente al mar
1900. Echar porras desde la orilla
1901. Contar chismes boca abajo sobre la toalla
1902. Reírse de una broma que sólo ellos entienden
1903. Presentarle sus amigos a los de al lado
1904. Brindar con los pies en el agua
1905. Quedarse callados viendo el mar juntos
1906. Ayudar a levantarse jalando de las dos manos

### Fotos en la playa

1907. Meter el celular en una funda contra el agua
1908. Buscar señal levantando el celular
1909. Hincarse para tomar la foto desde abajo
1910. Entrar al agua vestido por la foto
1911. Saltar todos a la cuenta de tres para la foto
1912. Repetir la foto porque alguien cerró los ojos
1913. Detener el sol entre los dedos para la foto
1914. Fingir que empuja una palmera
1915. Posar de espaldas viendo el mar
1916. Caminar hacia la cámara fingiendo naturalidad
1917. Pedir que se quite el que sale atrás
1918. Colarse en la foto de otros
1919. Tomar la foto justo cuando llega la ola
1920. Salvar el celular de la ola
1921. Poner el celular en la arena con el contador
1922. Correr para alcanzar a salir en la foto
1923. Revisar la foto tapando el sol con la mano
1924. Hacer grande la foto para ver su cara
1925. Pedir que borren una foto
1926. Grabar el sonido de las olas
1927. Grabar un saludo para alguien que no vino
1928. Tomar una foto a sus pies en la arena
1929. Guardar el celular para ver el momento

### El atardecer en la playa

1930. Avisar a todos que ya se va a meter el sol
1931. Voltear las sillas hacia el sol
1932. Correr para no perderse el atardecer
1933. Sentarse en fila viendo al mar
1934. Quitarse los lentes de sol para ver los colores
1935. Taparle el sol a otro con la mano en broma
1936. Contar los últimos segundos del sol
1937. Buscar el rayo verde
1938. Quedarse callados cuando desaparece el sol
1939. Soltar el aire después del último rayo
1940. Dar un beso con el sol detrás
1941. Pasear despacio con la luz dorada
1942. Ver las sombras largas y jugar con ellas
1943. Hacer figuras con la sombra de las manos
1944. Saludar a la luna que sale del otro lado
1945. Ponerse un suéter sobre el traje de baño
1946. Prender las linternas de la arena
1947. Buscar las sandalias cuando ya no se ve
1948. Mojarse los pies en el mar oscuro
1949. Mover el agua para ver si brilla
1950. Oír las olas con los ojos cerrados
1951. Acostarse en la arena todavía tibia
1952. Buscar la primera estrella
1953. Contar un sueño viendo al mar
1954. Decir «cinco minutos más» y quedarse una hora

### Caminar, ejercitarse y calmarse junto al mar

1955. Trotar descalzo por la orilla
1956. Esquivar olas mientras trota
1957. Parar a tomar aire con las manos en la cintura
1958. Tomarse el pulso viendo el reloj
1959. Hacer sentadillas en la arena
1960. Hacer desplantes a lo largo de la playa
1961. Correr de una palmera a otra
1962. Extender el tapete mirando al mar
1963. Perder el equilibrio en la arena durante el yoga
1964. Respirar al ritmo de las olas
1965. Meditar mientras el agua le toca los pies
1966. Hacer movimientos lentos de tai chi
1967. Caminar solo con las manos en la espalda
1968. Detenerse a pensar lanzando piedritas
1969. Sentarse en una roca a escribir
1970. Dibujar el paisaje en una libreta
1971. Hablar con el mar en voz baja
1972. Dejar una flor en el agua
1973. Aventar una piedra con todas sus fuerzas para desahogarse
1974. Trepar a las rocas buscando dónde pisar
1975. Asomarse a una poza entre las rocas
1976. Dejar que le caiga la brisa de una ola que rompe
1977. Volver por el mismo camino siguiendo sus huellas

### Recoger, irse y quienes cuidan la playa

1978. Sacudir la toalla de espaldas al viento
1979. Avisar antes de sacudir la toalla
1980. Revisar la arena por si olvidó algo
1981. Buscar un arete perdido pasando los dedos
1982. Vaciar la arena de la cubeta
1983. Tapar el hoyo antes de irse
1984. Desinflar el flotador sentándose encima
1985. Exprimir los trajes mojados
1986. Meter lo mojado en una bolsa aparte
1987. Contar los pares de sandalias
1988. Golpear las sandalias una contra otra
1989. Regresar por un último vistazo al mar
1990. Caminar cansado con la toalla al cuello
1991. Encontrar arena en la bolsa al llegar
1992. Vigilar el mar desde la torre con los binoculares
1993. Tocar el silbato y hacer señas de salir del agua
1994. Cambiar la bandera de color
1995. Correr al agua con la tabla de rescate
1996. Remolcar a un nadador cansado
1997. Alinear los camastros por la mañana
1998. Cepillar la arena de un camastro
1999. Quitar algas con el rastrillo
2000. Llevar bebidas por la arena sin tirar una gota

### Caer en paracaídas

2001. Ponerse el overol de salto
2002. Ajustarse el arnés tirando de las correas
2003. Revisar el arnés de otro y darle dos golpecitos
2004. Subir a la avioneta con el paracaídas en la espalda
2005. Sentarse en fila dentro de la avioneta
2006. Bajarse los lentes de salto
2007. Asomarse a la puerta abierta
2008. Sentir el golpe de aire en la cara
2009. Decir «ya no quiero» en la puerta
2010. Colgar los pies fuera de la avioneta
2011. Dejarse caer hacia adelante
2012. Dar una maroma al salir
2013. Caer con brazos y piernas abiertos
2014. Caer con los cachetes temblando por el viento
2015. Gritar en plena caída
2016. Hacer señas con las manos en el aire
2017. Tomarse de las manos en rueda mientras caen
2018. Revisar el altímetro de la muñeca
2019. Jalar la cinta para abrir
2020. Sentir el tirón cuando se abre
2021. Mirar arriba para ver si abrió bien
2022. Dirigir el paracaídas jalando de un lado
2023. Levantar las piernas para aterrizar
2024. Aterrizar corriendo unos pasos
2025. Recoger la tela del paracaídas en los brazos

### Volar sobre la isla

2026. Extender la vela del parapente en el pasto
2027. Correr cuesta abajo para despegar
2028. Despegar los pies y seguir corriendo en el aire
2029. Acomodarse en la silla del parapente
2030. Volar con las piernas estiradas
2031. Buscar aire caliente para subir más
2032. Inclinar el cuerpo para dar vuelta
2033. Señalar su villa desde el aire
2034. Saludar desde el aire a los de abajo
2035. Volar colgado de un ala delta
2036. Subirse a la canasta de un globo
2037. Prender el quemador del globo
2038. Bajar la voz por el silencio de allá arriba
2039. Asomarse de puntitas desde la canasta
2040. Tirar un hilo para ver el viento
2041. Agacharse para el aterrizaje del globo
2042. Volar amarrado detrás de una lancha
2043. Mojarse los pies al bajar y volver a subir
2044. Subir al helicóptero agachado
2045. Ponerse los audífonos del helicóptero
2046. Pegar la frente a la ventanilla
2047. Tomar fotos por la ventanilla
2048. Taparse los oídos por el despegue
2049. Tragar saliva para destaparse los oídos
2050. Bajarse con las piernas temblando

### Colgarse y cruzar por cuerdas

2051. Ponerse el casco y abrocharlo
2052. Engancharse al cable
2053. Jalar el gancho para comprobar que aguanta
2054. Quedarse congelado en la orilla de la plataforma
2055. Contar tres y lanzarse
2056. Dejarse empujar por el guía
2057. Deslizarse sentado por el cable
2058. Soltar las manos a medio camino
2059. Girar sin querer sobre el cable
2060. Encoger las piernas al pasar entre ramas
2061. Frenar con la mano enguantada
2062. Llegar a la plataforma y abrazar el poste
2063. Quedarse a medias y jalarse con las manos
2064. Cruzar un puente de tablas separadas
2065. Hacer temblar el puente para asustar a otro
2066. Caminar sobre una cuerda con otra arriba
2067. Trepar una red
2068. Columpiarse de una cuerda
2069. Soltarse de la cuerda sobre el agua
2070. Bajar en rapel de espaldas
2071. Buscar con el pie dónde apoyarse
2072. Dar cuerda poco a poco
2073. Descansar colgado del arnés
2074. Animar al que se quedó atorado
2075. Besar el suelo al terminar

### Subirse a un árbol

2076. Darle la vuelta al árbol buscando por dónde
2077. Tomar la rama baja y probar si aguanta
2078. Saltar para alcanzar una rama
2079. Poner el pie en la horqueta del tronco
2080. Hacer escalerita con las manos para subir a otro
2081. Subir abrazado al tronco
2082. Subir una palmera con un lazo en los pies
2083. Impulsarse a la siguiente rama
2084. Colgarse de una rama con las dos manos
2085. Colgarse de cabeza por las rodillas
2086. Sentarse a horcajadas en una rama
2087. Balancear los pies desde la rama
2088. Recargar la espalda en el tronco arriba del árbol
2089. Caminar por una rama gruesa con los brazos abiertos
2090. Sacudir una rama para que caiga la fruta
2091. Aventarle una fruta al de abajo
2092. Cachar la fruta que tiran del árbol
2093. Esconderse entre las hojas
2094. Hacer un ruido desde arriba para que volteen
2095. Ver la isla desde la copa
2096. Rasparse la rodilla y sobarse
2097. Quitarse hojas del pelo
2098. Buscar cómo bajar
2099. Bajar deslizándose por el tronco
2100. Brincar desde la rama más baja

### Dentro de un árbol y en la casa del árbol

2101. Meterse de lado al hueco de un tronco
2102. Asomar sólo la cabeza por el hueco
2103. Hablar adentro del tronco para oír cómo suena
2104. Tocar las paredes de madera por dentro
2105. Ver hacia arriba por el tronco hueco
2106. Cubrirse de la lluvia dentro del árbol
2107. Jugar a que es su casa
2108. Dejar un recado escondido en el hueco
2109. Contar los anillos de un tronco cortado
2110. Pegar la oreja al tronco
2111. Sentarse entre las raíces grandes
2112. Subir la escalera de caracol alrededor del tronco
2113. Subir una canasta con una cuerda
2114. Abrir la trampilla del piso
2115. Entrar gateando por la trampilla
2116. Sentir cómo se mueve la casa con el viento
2117. Asomarse por la baranda entre las ramas
2118. Dormir en la hamaca de red suspendida
2119. Mirar hacia abajo por la red
2120. Acostarse boca abajo sobre la red
2121. Leer pegado a la ventana redonda
2122. Darle los buenos días a un ave desde la cama
2123. Prender el farol colgado de la rama
2124. Cenar entre las copas de los árboles
2125. Tirarse por la resbaladilla del árbol

### Brincar

2126. Brincar con los pies juntos
2127. Brincar en un solo pie
2128. Brincar de piedra en piedra
2129. Brincar de un tronco a otro
2130. Brincar una barda apoyando la mano
2131. Brincar un escalón de dos en dos
2132. Brincar el último escalón
2133. Brincar para tocar una hoja alta
2134. Brincar para tocar el marco de la puerta
2135. Brincar en la cama
2136. Brincar en un trampolín
2137. Rebotar sentado y volver a pararse
2138. Hacer una maroma en el aire
2139. Brincar abriendo brazos y piernas
2140. Brincar tomados de las manos
2141. Brincar sobre la espalda de otro agachado
2142. Brincar en costales
2143. Jugar al avioncito
2144. Brincar a los brazos de alguien
2145. Brincar chocando los talones
2146. Brincar para ver por encima de la gente
2147. Brincar en el concierto con la mano arriba
2148. Brincar para subirse el pantalón
2149. Brincar para entrar en calor
2150. Brincar un charco y caer justo adentro

### Bucear

2151. Ponerse el traje de neopreno a jalones
2152. Pedir que le suban el cierre del traje
2153. Cargar el tanque con ayuda
2154. Abrochar el chaleco de buceo
2155. Revisar la presión del tanque
2156. Purgar el regulador
2157. Hacer la señal de «listo» al compañero
2158. Echarse de espaldas desde la lancha
2159. Dar el paso de gigante desde el muelle
2160. Bajar por la cuerda del ancla
2161. Compensar los oídos apretándose la nariz
2162. Mirar el profundímetro
2163. Controlar la flotación con el chaleco
2164. Quedarse suspendido sin moverse
2165. Alumbrar entre los corales con la lámpara
2166. Señalar un pulpo
2167. Nadar junto a una tortuga sin tocarla
2168. Dejar pasar una manta raya por encima
2169. Tomarse de las manos bajo el agua
2170. Escribir en la pizarra submarina
2171. Hacer la señal de que queda poco aire
2172. Compartir aire con el compañero
2173. Esperar a cinco metros antes de subir
2174. Subir despacio siguiendo sus burbujas
2175. Quitarse el visor y contar lo que vio

### Caminar por el fondo del mar

2176. Ponerse el casco de cristal con aire
2177. Bajar al fondo por la escalera
2178. Pisar el fondo por primera vez
2179. Dar pasos largos y lentos como en la luna
2180. Levantar una nube de arena al pisar
2181. Avanzar inclinado contra el agua
2182. Empujar el agua con las manos para avanzar
2183. Seguir la cuerda guía
2184. Darse vuelta despacio para no perder el equilibrio
2185. Brincar y caer lentito
2186. Agacharse a ver un caracol en el fondo
2187. Dejar que los peces rodeen el casco
2188. Estirar la mano y que los peces se abran
2189. Ver la superficie brillar desde abajo
2190. Mirar pasar la sombra de una lancha
2191. Sentarse en una piedra del fondo
2192. Hacer como que nada pasa y saludar
2193. Posar junto al coral sin tocarlo
2194. Caminar de la mano en el fondo
2195. Bailar en cámara lenta
2196. Jugar a pelear en cámara lenta
2197. Oír su propia respiración
2198. Reírse y empañar el casco
2199. Señalar hacia arriba para subir
2200. Subir la escalera sintiendo de nuevo el peso

### Chapotear

2201. Golpear el agua con las palmas
2202. Patalear sentado en la orilla
2203. Patalear agarrado de la orilla
2204. Echar agua con las dos manos
2205. Echar agua hacia arriba y dejar que le caiga
2206. Girar levantando agua con los brazos
2207. Cubrirse la cara en una guerra de agua
2208. Voltearse de espaldas para que no le den en la cara
2209. Rendirse en la guerra de agua
2210. Lanzar un chorro apretando las manos
2211. Echar agua por la boca como fuente
2212. Sentarse de golpe en lo bajito
2213. Dar pisotones en el agua bajita
2214. Correr en el agua con las rodillas altas
2215. Caerse sentado en el agua y reírse
2216. Meterse abajo de un chorro
2217. Tapar el chorro con la mano
2218. Sentir el masaje del agua en los hombros
2219. Resbalar por el tobogán
2220. Llegar del tobogán haciendo olas
2221. Hacer remolinos con todos girando
2222. Perseguir una pelota en el agua
2223. Montarse en una dona inflable
2224. Voltearle el inflable a otro
2225. Quedarse con los dedos arrugados y enseñarlos

### Bañarse

2226. Prender la regadera y hacerse para atrás
2227. Esperar a que salga caliente
2228. Meter primero un pie
2229. Brincar porque salió fría
2230. Regular el agua con pequeños toques
2231. Subirle a la presión y suspirar
2232. Quedarse parado bajo el agua sin hacer nada
2233. Dejar que el agua le caiga en la nuca
2234. Echar la cabeza atrás para mojarse el pelo
2235. Ponerse champú en la palma
2236. Hacer espuma en el pelo
2237. Hacerse un peinado con la espuma
2238. Enjuagarse el champú con los ojos cerrados
2239. Buscar la toalla a ciegas porque le entró jabón
2240. Tallarse la espalda con el cepillo largo
2241. Pasarse la esponja por los brazos
2242. Recoger el jabón que se resbaló
2243. Lavarse los pies parado en uno solo
2244. Cantar en la regadera usando el cepillo de micrófono
2245. Pensar en la regadera viendo a la nada
2246. Dibujar en el vidrio empañado
2247. Cerrar la regadera y sacudirse el agua
2248. Jalar el agua del vidrio con el jalador
2249. Salir pisando sólo el tapete
2250. Sentir el frío al salir

### Abrir y cerrar llaves

2251. Abrir la llave con el dorso de la mano
2252. Subir la palanquita con un dedo
2253. Girar la llave de agua caliente
2254. Mezclar caliente y fría hasta que quede
2255. Retirar la mano porque quema
2256. Poner las manos en forma de cuenco
2257. Tomar agua de la llave con las manos
2258. Llenar un vaso en la llave
2259. Dejar correr el agua mientras se ve al espejo
2260. Cerrar la llave con el codo
2261. Apretar una llave que gotea
2262. Regresar a cerrar la llave que dejó abierta
2263. Regañar a otro por dejar la llave abierta
2264. Tapar el lavabo y llenarlo
2265. Destapar el lavabo y ver el remolino
2266. Aguantar la cara dentro del agua fría del lavabo
2267. Tener los puños de la camisa mojados y sacudirlos
2268. Limpiar las gotas de la cubierta
2269. Llenar un florero en la tarja
2270. Enjuagar una copa
2271. Abrir la llave de la tina y sentarse a esperar
2272. Medir el agua de la tina con el codo
2273. Cerrar la llave de la tina con el pie
2274. Abrir la manguera del jardín
2275. Doblar la manguera para sorprender a alguien

### Cortinas, ventanas y luz

2276. Picar el botón para abrir las cortinas
2277. Ver cómo se recorre sola la cortina
2278. Detener la cortina a la mitad
2279. Abrir las cortinas de un jalón con las dos manos
2280. Asomarse por una rendija de la cortina
2281. Deslumbrarse al abrir la cortina
2282. Taparse la cara porque le abrieron la cortina
2283. Cerrar la cortina para cambiarse
2284. Envolverse jugando en la cortina
2285. Hacerse a un lado de la cortina que vuela
2286. Subir la persiana poquito a poco
2287. Bajar la persiana al mediodía
2288. Correr el ventanal con todo el cuerpo
2289. Dejar entrar el aire y respirarlo
2290. Cerrar el ventanal por la lluvia
2291. Apoyar la frente en el vidrio
2292. Seguir con el dedo una gota en el vidrio
2293. Saludar desde la ventana
2294. Buscar el apagador tentando la pared
2295. Prender y apagar hasta encontrar la luz correcta
2296. Bajar la intensidad de la luz
2297. Prender la lámpara de lectura
2298. Apagar la luz y apurarse a la cama
2299. Pedir desde la cama que apaguen la luz
2300. Salir al balcón y dejar la puerta entreabierta

### Sentarse y acostarse en la cama

2301. Sentarse en la orilla de la cama a quitarse los zapatos
2302. Sentarse en medio de la cama con las piernas cruzadas
2303. Rebotar sentado para probar el colchón
2304. Dejarse caer de cara en la cama
2305. Acostarse atravesado
2306. Acostarse con los pies colgando
2307. Acostarse de lado con la cabeza en la mano
2308. Acostarse abrazando una almohada
2309. Acostarse en forma de estrella
2310. Hacerse bolita
2311. Rodar hasta el otro lado de la cama
2312. Gatear por la cama hasta su lugar
2313. Acomodarse tres almohadas en la espalda
2314. Poner una almohada entre las rodillas
2315. Subirse la sábana hasta la barbilla
2316. Meter los pies fríos bajo la cobija
2317. Platicar viendo al techo
2318. Platicar de frente con la cabeza en la almohada
2319. Alcanzar el celular sin levantarse
2320. Quitarle a otro la mitad de la cama
2321. Estirar todo el cuerpo al despertar
2322. Taparse la cara con la sábana por el sol
2323. Incorporarse apoyado en los codos
2324. Bajar un pie y tentar el piso
2325. Quedarse sentado con el pelo alborotado

### Cambiarse de ropa

2326. Entrar al vestidor y cerrar la puerta
2327. Cambiarse detrás del biombo
2328. Salir ya cambiado preguntando «¿cómo me veo?»
2329. Sacarse la playera por la cabeza
2330. Atorarse con la playera en la cabeza
2331. Ponerse la playera al revés y corregirla
2332. Meter una pierna al pantalón brincando
2333. Ponerse el pantalón sentado
2334. Meter la panza para abrochar el botón
2335. Ponerse un vestido por arriba
2336. Ponerse un vestido por abajo
2337. Girar la falda hasta que quede derecha
2338. Ponerse la camisa y abotonarla de abajo hacia arriba
2339. Descubrir que se brincó un botón
2340. Desabotonarse el cuello con alivio
2341. Ponerse una chamarra en el aire
2342. Ayudar a otro a ponerse el abrigo
2343. Doblarse las bastillas del pantalón
2344. Amarrarse un vestido en el cuello
2345. Cambiarse los zapatos por sandalias
2346. Dejar la ropa tirada en la silla
2347. Echar la ropa al cesto como canasta
2348. Probarse tres cosas y volver a la primera
2349. Cortar una etiqueta con los dientes
2350. Ponerse el traje de baño debajo de la ropa

### Explorar la selva

2351. Apartar una hoja gigante con el brazo
2352. Agacharse bajo una liana
2353. Jalar una liana para ver si aguanta
2354. Columpiarse de una liana
2355. Abrir paso sin romper las plantas
2356. Seguir al guía pisando donde pisa
2357. Pararse en seco porque el guía levantó la mano
2358. Escuchar un crujido y quedarse inmóvil
2359. Señalar un mono imaginario en broma
2360. Buscar con los ojos un ave que canta
2361. Mojarse con el agua que guarda una hoja
2362. Hacer un vaso con una hoja
2363. Oler una hoja triturada entre los dedos
2364. Tocar el musgo
2365. Resbalarse en el lodo
2366. Quitarse el lodo de la bota con una rama
2367. Cruzar un tronco caído sentado
2368. Cruzar un tronco caído de pie
2369. Meter la mano en una cascada
2370. Ponerse debajo de una cascada
2371. Nadar en una poza
2372. Rociarse repelente dando una vuelta
2373. Revisarse los brazos por si hay piquetes
2374. Orientarse con el sol
2375. Marcar el camino con piedritas

### Subir al volcán

2376. Amarrarse bien las botas antes de subir
2377. Escoger un palo para caminar
2378. Repartir agua antes de salir
2379. Marcar el paso del grupo
2380. Subir en zigzag
2381. Subir a cuatro patas en lo más empinado
2382. Resbalarse en la piedrita suelta
2383. Avisar «¡piedra!» a los de abajo
2384. Darle la mano al que viene atrás
2385. Empujar a otro por la espalda para subir
2386. Preguntar si ya mero llegan
2387. Mentir diciendo que ya falta poco
2388. Mojarse la gorra con agua
2389. Quitarse una piedra de la bota
2390. Comer nueces en el descanso
2391. Sentir el calor de la roca con la mano
2392. Dar una vuelta completa viendo todo el paisaje
2393. Sentarse en la cima sin hablar
2394. Poner una piedra en el montoncito de la cima
2395. Gritar su nombre desde la cima
2396. Firmar la libreta de la cima
2397. Abrazar a todos en la cima
2398. Bajar frenando con los talones
2399. Bajar de lado
2400. Quitarse las botas al llegar y mover los dedos

### Sobre ruedas por los caminos

2401. Subirse a la bicicleta pasando la pierna
2402. Empujarse con un pie para arrancar
2403. Tambalearse al arrancar
2404. Pedalear parado en la subida
2405. Dejar de pedalear en la bajada
2406. Soltar una mano del manubrio
2407. Soltar las dos manos y presumir
2408. Tocar la campanita
2409. Frenar poniendo el pie
2410. Llevar a alguien en la parte de atrás
2411. Acomodar la cadena salida
2412. Bajarse y empujar la bicicleta
2413. Recargar la bicicleta en una palmera
2414. Patinar con los brazos abiertos
2415. Agarrarse de otro para aprender a patinar
2416. Caerse sentado al patinar
2417. Andar en patineta con un pie
2418. Subirse al patín eléctrico
2419. Echarse de reversa volteando
2420. Asomarse del carrito para saludar
2421. Agarrar el techo del carrito en la curva
2422. Ceder el volante
2423. Estacionarse y dar un paso para revisar
2424. Ayudar a empujar un carrito
2425. Correr para alcanzar el transporte

### La fiesta y la celebración

2426. Entrar bailando
2427. Hacer una entrada para que todos volteen
2428. Pedirle una canción al DJ
2429. Arremangarse para bailar en serio
2430. Meterse al centro de la rueda
2431. Aventar a alguien al centro de la rueda
2432. Bailar en línea siguiendo a otros
2433. Equivocarse de paso y seguir
2434. Agacharse poco a poco con la música
2435. Pasar por debajo de un palo bailando
2436. Levantar en hombros al festejado
2437. Lanzar el ramo
2438. Pelearse por cachar el ramo
2439. Lanzar pétalos a los novios
2440. Cortar el pastel entre dos manos
2441. Embarrarle betún en la nariz a alguien
2442. Pegarle a la piñata con los ojos vendados
2443. Tirarse por los dulces
2444. Prender luces de bengala
2445. Dibujar en el aire con una bengala
2446. Ver los fuegos artificiales con la boca abierta
2447. Contar hacia atrás para el año nuevo
2448. Comerse las doce uvas
2449. Dar el abrazo de año nuevo a desconocidos
2450. Irse con los zapatos en la mano al amanecer

### Los segundos en que parece que no pasa nada

2451. Quedarse con la mirada fija y volver en sí
2452. Tomar aire para hablar y arrepentirse
2453. Tocarse la punta de la nariz
2454. Tocarse el lóbulo de la oreja
2455. Pasarse la lengua por los dientes
2456. Morder la patilla de los lentes
2457. Subirse los lentes con un dedo
2458. Rascarse la barba pensando
2459. Enredarse un mechón en el dedo
2460. Jalarse la manga hacia abajo
2461. Meter el pulgar en la presilla del pantalón
2462. Rascarse un pie con el otro
2463. Dejar caer los brazos con cansancio
2464. Balancear los brazos mientras espera
2465. Golpearse los muslos al ritmo de algo
2466. Inflar un cachete y luego el otro
2467. Soltar aire haciendo vibrar los labios
2468. Leer un letrero moviendo los labios
2469. Sonreírle a un bebé ajeno
2470. Olerse la muñeca donde se puso perfume
2471. Mirar la hora y olvidarla de inmediato
2472. Enderezarse al notar que está encorvado
2473. Sentir que lo miran y voltear
2474. Cruzar la mirada con un extraño y sonreír
2475. Quedarse a la sombra de un pensamiento bonito

### Sobre el agua, detrás de una lancha

2476. Subirse a la banana inflable abriendo las piernas
2477. Agarrarse fuerte de la correa al arrancar
2478. Hacer la seña de «más rápido» al de la lancha
2479. Hacer la seña de «más despacio»
2480. Inclinarse todos al mismo lado en la curva
2481. Salir volando de la banana en una vuelta
2482. Flotar con el chaleco esperando a la lancha
2483. Subir de nuevo jalado por los demás
2484. Agarrar la barra del esquí en cuclillas
2485. Pararse en los esquís cuando la lancha jala
2486. Cruzar la estela dando un brinquito
2487. Soltar la barra y hundirse despacio
2488. Arrodillarse en la tabla jalada por la lancha
2489. Dar un salto con la moto de agua
2490. Abrazar la cintura del que maneja la moto de agua
2491. Levantarse sobre el agua con botas de chorro
2492. Perder el equilibrio en el chorro y caer
2493. Pedalear en un bote de pedales
2494. Discutir hacia dónde pedalear
2495. Recostarse en la red del catamarán
2496. Colgarse hacia afuera del velero para equilibrarlo
2497. Agachar la cabeza cuando pasa la vela
2498. Meter la mano al agua con la lancha andando
2499. Ponerse de pie en la lancha y agarrarse en una ola
2500. Frotarse los brazos cansados al terminar

## 18. Fuentes

**Leídas directo, en su archivo**

- [1] MakeHuman (MPFB), esqueleto estándar de 163 huesos: de ahí salen `spine_04`, `neck_02` y `jaw`, llevados al cuerpo de la V1. Al probar el método con los huesos que sí se conocían, falló 0.3 cm en el caso típico y 2.8 en el peor. https://github.com/makehumancommunity/mpfb2
- [4] OpenStax, *Anatomy and Physiology*: 206 huesos y su reparto, cuello y respiración. https://openstax.org/details/books/anatomy-and-physiology-2e
- [6] MyoSuite, modelos de espalda, cuello, brazo y mano. https://github.com/MyoHub/myo_sim
- [8] OpenSim, modelo de cuerpo completo Rajagopal 2016. https://github.com/opensim-org/opensim-models
- [16] OpenSim, modelo de muñeca y mano `WristModel`. https://github.com/opensim-org/opensim-models

**Consultadas por buscador**

Estas páginas no se pudieron abrir completas desde aquí; el dato viene del resumen o la tabla que mostró el buscador. Sirven para trabajar. Si algún día se publican estos números, conviene abrir el estudio original.

- [2] Radiografías de dedos de adultos, *Journal of Musculoskeletal Surgery and Research*. Sus autores avisan que les salieron más cortos que en otros países. https://journalmsr.com/radiological-analysis-of-finger-length-ratio-and-dimensional-profile-of-finger-anatomy-morphology/
- [3] Largo de los huesos de la palma en mujeres. https://pmc.ncbi.nlm.nih.gov/articles/PMC10837299
- [5] Esqueleto del maniquí de Unreal Engine 5. https://cosindra.ai/guides/ue5-manny-skeleton
- [7] Primer metacarpiano, *Int. J. Morphol.* 2013: 39.2 mm en mujeres y 40.9 en hombres. https://www.intjmorphol.com/wp-content/uploads/2016/09/Art_04_3132013.pdf
- [9] Physiopedia, valores normales de movimiento. https://www.physio-pedia.com/Range_of_Motion_Normative_Values
- [10] Departamento de Veteranos de Estados Unidos, espalda. https://mepss.vbatraining.org/Medical%20Issues/Musculoskeletal/codes/5239.stml
- [11] Clavícula. https://wikimsk.org/wiki/Shoulder_Biomechanics y https://www.kenhub.com/en/library/anatomy/sternoclavicular-joint
- [12] Estudio de los CDC con 674 personas sanas (Soucie, 2011), tabla reproducida. https://holsmanwellness.com/tools/range-of-motion-norms/
- [13] Valores de la Academia Americana de Cirujanos Ortopédicos. https://goniometer.io/range-of-motion y https://www.zdrovia.ca/resources/range-of-motion-norms/
- [14] Universidad de Queen's, mano y muñeca. https://elentra.healthsci.queensu.ca/community/carpaltunnelsyndrome:clinical_presentation/physical/motor
- [15] Movimiento de los huesos de la palma. https://pubmed.ncbi.nlm.nih.gov/11721246/ y https://pmc.ncbi.nlm.nih.gov/articles/PMC3788642/
- [17] Base del pulgar en 96 adultos, y giro en 101. https://pubmed.ncbi.nlm.nih.gov/28478845 y https://www.researchgate.net/publication/222892809_Normal_range-of-motion_of_trapeziometacarpal_joint
- [18] Pulgar, protocolo clínico. https://clinicaltrials.gov/study/NCT02148705
- [19] Dedo gordo del pie, Universidad de Queensland. https://podiatry-anatomy-app.qut.edu.au/content/joints/1st-mtp-joint-rom.html
- [20] Giro de la mandíbula al abrir. https://pubmed.ncbi.nlm.nih.gov/15777532/
- [21] Movimiento lateral de la mandíbula. https://opendentistryjournal.com/VOLUME/19/ELOCATOR/e18742106392815/FULLTEXT/
- [22] Movimiento de los ojos en personas sanas. https://iovs.arvojournals.org/article.aspx?articleid=2638575
- [23] Brazo y omóplato. https://www.physio-pedia.com/Scapulohumeral_Rhythm y https://pmc.ncbi.nlm.nih.gov/articles/PMC3377910
- [24] Apple, los 52 movimientos de cara. https://developer.apple.com/documentation/arkit/arfaceanchor/blendshapelocation
- [25] Respiración al máximo esfuerzo. https://www.sciencedirect.com/science/article/abs/pii/S0012369216373901 y https://www.acc.org/Latest-in-Cardiology/Articles/2021/04/13/13/12/Cardiopulmonary-Exercise-Testing-in-Athletes
- [26] Parpadeo en 150 personas (Bentivoglio, 1997). https://movementdisorders.onlinelibrary.wiley.com/doi/abs/10.1002/mds.870120629
- [27] Duración del parpadeo. https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0338262
- [28] Paradas de los ojos al ver un lugar. https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2013.00797/full y https://arxiv.org/pdf/2205.04121
- [29] Cambios de postura al estar de pie (Duarte y Zatsiorsky). https://www.researchgate.net/publication/13365312_Patterns_of_Center_of_Pressure_Migration_during_Prolonged_Unconstrained_Standing
- [30] Caminata diaria de 8,429 adultos japoneses. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7496516/
- [31] Paso al correr. https://clinicaltrials.gov/study/NCT03057522 y https://core.ac.uk/download/217292852.pdf

**Lo que no tiene fuente:** todo lo marcado con D. No son datos del cuerpo; son decisiones de cómo se arma y se ve.

<!-- RLR · Ricardo López Reyero -->
