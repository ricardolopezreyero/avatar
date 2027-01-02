<!-- RLR · Avatar — Ricardo López Reyero -->
# Avatar · avatar.capitaltorreon.com

Estudio para crear y afinar avatares 3D. Nació de la fábrica de avatares de [Isla La Encantada](https://github.com/ricardolopezreyero/isla)
y vive aparte para poder llevar la calidad al punto que se busca; después se conecta de regreso para que cada persona cree el suyo.

| Qué | Dónde |
|---|---|
| El historial | [`web/historial/`](web/historial/index.html): todas las versiones, de la 1 a la 8, con su foto para descargar, su página en 3D y la comparación. Las fotos salen con `fabrica/historial/viejas.cjs`, `ocho.cjs` y `arma.py`; la página la escribe `pagina.py` y la revisa `prueba.cjs`. |
| La página | [`web/index.html`](web/index.html) es la **V5**: mujeres con 83 huesos, 52 gestos y movimiento propio. Arriba se escoge quién: **V5.1** (el molde), **V5.2** (nació de ella, mejorada) **V5.3** (hija de la 5.2) o **V5.4 a V5.6** (nacen de la 5.2 con otro parentesco, piel, pelo y ojos). **H1** es el primer hombre, con su propio molde. El motor está en `web/cinco/` y los movimientos en `web/movimientos/`. De la V1 a la V4 sólo queda la foto (`web/antes/`) |
| La fábrica | [`fabrica/`](fabrica/): de una **receta** (números) sale el avatar completo en ~20 segundos |
| Las recetas | [`fabrica/recetas.py`](fabrica/recetas.py) |
| El cabello hecho con código | [`fabrica/pelo.py`](fabrica/pelo.py) |
| La auditoría del esqueleto | [`fabrica/anatomia.py`](fabrica/anatomia.py) |
| Licencias | [`CREDITOS.md`](CREDITOS.md) |
| Reglas | [`CLAUDE.md`](CLAUDE.md) |

## Cómo va (29-dic-2026)

| | |
|---|---|
| Receta anterior (`mujer`, como llegó de Isla) | ![antes](docs/img/01-receta-anterior.jpg) |
| Receta nueva (`ella`) | ![ahora](docs/img/02-ella-01.jpg) |
| Cuerpo base de `ella` | ![cuerpo base](docs/img/03-ella-01-cuerpo-base.jpg) |
| El estudio en el navegador, con la vista de esqueleto | ![estudio](docs/img/04-estudio-web.jpg) |
| Brazos, antes y después de la auditoría | ![brazos](docs/img/05-brazos-antes-y-ahora.jpg) |
| Rostro, antes y después de la pasada de realismo | ![rostro](docs/img/06-rostro-antes-y-ahora.jpg) |
| Cuerpo atlético, antes y ahora | ![cuerpo](docs/img/07-cuerpo-atletico-antes-y-ahora.jpg) |
| Versión A (la de aquí) contra versión B (candidata MetaHuman) | ![a-b](docs/img/08-version-a-contra-b.jpg) |

**Lo que ya hay:** una mujer sintética (`ella`) con cara proporcionada, ropa, cuerpo base, seis gestos, parpadeo, y dos
movimientos (de pie y caminar). El estudio gira, acerca y cambia de atuendo con un botón.

**Lo que todavía no:** no se ve como una fotografía. La base humana gratuita (MakeHuman) llega a «videojuego bueno»: el pelo
ya es de mechones, pero la piel es plana, los ojos se ven de muñeca y la sonrisa es rígida. Ver «Siguientes pasos».

## De adentro hacia afuera

El avatar se revisa empezando por los huesos. En cada construcción, `fabrica/anatomia.py` mide el esqueleto y contesta:

1. **Proporciones:** ¿cada hueso mide lo que mide en una persona real? Compara 13 medidas (altura de ojos, mentón, codo,
   cadera, muñeca, punta de los dedos, rodilla y tobillo; largo de antebrazo, mano, muslo y pierna; brazos en cruz)
   contra las fracciones de la estatura de Drillis y Contini (1966), como las reproduce Winter, *Biomechanics and Motor
   Control of Human Movement*.
2. **Simetría:** ¿izquierda y derecha miden lo mismo?
3. **Encaje:** ¿cada articulación queda dentro de la piel, con carne alrededor por los ocho lados?

La primera vez que corrió encontró que **los brazos salían cortos**: la muñeca 5.5 cm arriba de su lugar y la punta de los
dedos 7.4 cm. Corregidos en la receta (huesos del brazo, antebrazo y mano), hoy `ella` da 13 de 13 medidas dentro de lo
normal, simetría exacta y 16 de 16 articulaciones dentro de la piel. El resultado viaja dentro del GLB y el estudio lo
enseña en «Por dentro».

Por eso la receta va en capas, en este orden: **1. huesos** (largos), **2. músculo**, **3. grasa**, **4. piel y facciones**.

Lo que esto **no** es: no hay músculos ni grasa modelados como piezas aparte. Músculo y grasa son deslizadores que le dan
forma a la piel. Modelar los 600 músculos uno por uno no cambiaría lo que se ve en pantalla; lo que hoy limita la calidad
está en la superficie (pelo, piel, ojos, boca). Si más adelante se quiere que la carne se mueva al doblar una articulación,
el paso es agregar formas correctivas por articulación, no anatomía completa.

Pendiente de esta parte: cotejar la tabla de referencia contra el libro (se transcribió de memoria), y usar una tabla
aparte para mujer y para hombre.

## Nueva base: «ella» sobre MetaHuman

![ella](docs/img/09-ella-metahuman.jpg)

Se decidió seguir con la versión B. `fabrica/metahuman/` arma una mujer original (no es nadie real) con piezas MetaHuman:
cabeza, camisa, pantalón y manos de Ada; pelo, tenis y piel clara de Taro; y las piernas atléticas de la versión A.

1. `junta.py` reúne las piezas y la posición de los huesos en un archivo de trabajo.
2. `funde.py` esculpe la cara, alarga y aparta la melena, baja los brazos, corta los shorts, ajusta las piernas y empareja
   el tono de piel. Todos los números están en `receta_ella.py`.
3. `web/b/index.html?personaje=ella&base=<dirección>` la muestra con luz de retrato.

**El modelo que resulta no se sube**: contiene material de Epic Games y falta confirmar la licencia para publicarlo.
**Pendiente:** no trae esqueleto (está fija; sólo mueve la cara), la mirada y la línea del pelo se pueden pulir, y los
mechones largos son los de Taro estirados.

## Dos versiones para escoger

- **Versión A**, la de este repositorio: `web/v1/index.html`. Se construye sola desde una receta y cualquiera puede
  cambiarla, pero parte de un maniquí gratuito y se nota.
- **Versión B**, candidata traída de GitHub: `web/b/index.html`. Es un MetaHuman de Epic Games convertido para three.js;
  se ve mucho más real, pero la persona se diseña en Unreal Engine y no en la página.
- **Lado a lado:** `web/comparar.html`. Los detalles, la búsqueda y lo que falta confirmar están en
  [`candidatos/README.md`](candidatos/README.md).

## Cuerpo atlético

El cuerpo de `ella` se rehízo de principio a fin en cuatro pasos, todos desde la receta:

1. **Volumen:** mucho músculo y poca grasa en los controles generales, más hombros, dorsales, cintura angosta, brazos,
   muslos, pantorrillas y glúteos uno por uno (capas 2 y 3 de la receta).
2. **Relieve** (`fabrica/musculos.py`): se mide en la malla qué sobresale y qué queda hundido a la escala de un
   músculo y se acentúa, en la forma y en el color de la piel. No inventa músculos: subraya los que ya están.
3. **Abdomen:** el recto abdominal sí se dibuja (línea alba, líneas semilunares y las tres intersecciones tendinosas),
   colocado a partir del ombligo que se busca en la propia malla. Los surcos anchos van en la malla; el dibujo fino se
   pinta punto por punto.
4. **Postura:** pecho afuera, hombros atrás, cuello erguido y brazos rectos junto al cuerpo (`postura` en la receta, en
   grados; se suma a los clips de estar de pie y caminar).

Después se bajó a un atlético estilizado (el primer intento salió de fisicoculturista) y el conjunto interior del cuerpo
base se volvió a dibujar con curvas en vez de recortarlo de la malla: escote redondo, sisa curva y orillas limpias.

La auditoría anatómica sigue pasando completa (13 de 13 proporciones, simetría y encaje) con el cuerpo nuevo.
Para un cuerpo menos marcado basta bajar `definicion` y `macro.muscle` en la receta.

## Rostro: lo que delataba al muñeco

Cada cosa se midió primero y se corrigió en la fábrica, no a mano sobre el modelo:

- **Labios:** en la base quedan entreabiertos y asomaban los dientes como una raya blanca. `cierra_labios` mide la
  rendija con rayos y junta los labios en la línea media.
- **Ojos:** la córnea ya no vela el iris (sólo suma su reflejo), el blanco se sombrea hacia las orillas y bajo el
  párpado de arriba, y el iris es de un color natural (`avellana`).
- **Pestañas:** las de abajo eran casi tan largas como las de arriba; `recorta_pestanas` las encoge hacia su raíz.
- **Piel:** `empareja_tono` quita el enrojecimiento de párpados, rodillas y codos que trae la textura de la base, y el
  rubor ya no sube hasta los ojos. `limpia_piel` borra de la textura la piel que la ropa tapa.
- **Sombras de contacto:** `oclusion` lanza rayos desde cada punto de la piel y oscurece (tirando a rojizo) lo que queda
  hundido: cuencas de los ojos, aletas de la nariz, comisuras, bajo la mandíbula, entre los dedos.
- **Forma de la cara:** mandíbula y mentón un poco más finos (ningún control pasa de 0.5).
- **Cejas y maquillaje:** cejas con pelo (`eyebrow008`) y maquillaje `ligero` (apenas un tinte).

## Cabello

El cabello ya no es la cáscara con foto de la base. `fabrica/pelo.py` lo genera: 620 mechones nacen del cuero cabelludo
(con una línea de nacimiento medida sobre la cabeza), se peinan hacia su lado de la raya, caen por gravedad resbalando
sobre cabeza, cuello y hombros, y se vuelven tiras finas con hebras dibujadas. El cuero se tiñe en la piel para que entre
mechones se vea pelo, y la orilla lleva pelusa de nacimiento. Se controla desde la receta: largo, raya, onda, tono y
cantidad de mechones.

Cada mechón se redondea (sin codos) y lleva más tramos cerca de la raíz; la orilla del nacimiento es un degradado
ralo, no puntitos, y cada mechón enmarca la cara a una distancia distinta para que el contorno no salga recto.

Pendiente: que se mueva al caminar (hoy va rígido con la cabeza), más estilos (corto, recogido, rizado) y probarlo en hombre.

## Verlo en tu computadora

```bash
npx -y wrangler@latest dev --port 8788
```

y abrir http://localhost:8788. En `/v1/`, `?avatar=ella&atuendo=base&vista=rostro` abre directo en una vista.

## Publicar (crea el dominio la primera vez)

Desde la computadora de Ricardo, en la raíz del repositorio:

```bash
env -u CLOUDFLARE_API_TOKEN -u CLOUDFLARE_ACCOUNT_ID npx -y wrangler@latest deploy
```

`wrangler.jsonc` pide el dominio propio `avatar.capitaltorreon.com`; Cloudflare crea el DNS y el certificado solo, igual que con Isla.

Antes de publicar, `web/cinco/datos/` debe tener los paquetes de la V5: no vienen en el repositorio (ver `.gitignore`) y sin ellos la página no carga.

## Fabricar un avatar

Una vez por máquina (Python 3.11; baja Blender como módulo, MPFB y los assets de MakeHuman a una carpeta fuera del repositorio):

```bash
sh fabrica/instala.sh ~/avatar-fabrica
```

Cada vez que cambie una receta:

```bash
sh fabrica/construye.sh ~/avatar-fabrica ella
```

Deja `web/modelos/ella.glb` y `web/modelos/ella_base.glb`. Para revisar con fotos fijas (las de arriba): servir una carpeta con
`fabrica/visor.html`, `lib/three` y `base/<nombre>.glb`, y correr `node fabrica/captura.cjs <url del visor> <carpeta> <nombre>`.

### Cómo es una receta

Una receta no modela nada a mano: son deslizadores sobre la base humana (edad, músculo, peso, proporciones, mezcla de orígenes
y ~40 detalles de cara y cuerpo), más piel, ojos, cejas, pelo y ropa. **Regla aprendida:** ningún deslizador de cara pasa de 0.5.
La receta anterior los llevaba hasta 1.45 y por eso la cara salía deformada.

### El cuerpo base

`--base` construye a la misma persona sin el atuendo y con un conjunto interior deportivo que es parte del modelo
(`prenda_interior` en `construye.py`). No existe una versión desnuda: la prenda va también pintada en la piel que tapa,
así que quitar su malla no descubre nada.

## Versión C: persona de MetaHuman hecha en Unreal y girada en el navegador

Es la que sigue adelante. **Una sola persona, siempre el mismo molde**: los cambios se suman a lo que ya hay.

1. `fabrica/unreal/` (dentro de Unreal, en la máquina rentada): `recetas.py` describe a la persona, `taller.py` la crea y la fotografía,
   `retoca.py` cambia zonas de la ya hecha dejando respaldo. `formas.py` y `pieles.py` sacan mallas y pieles.
2. `fabrica/web/texturas.py ORIGINALES SALIDA/t` deja la piel pareja, pinta las uñas y ajusta tamaños. Después `fabrica/web/deportivo.py GUIA.glb ORIGINALES SALIDA/t`
   marca apenas el abdomen y pinta el conjunto de gimnasio. `atleta.py` cambia medidas del cuerpo y `arma.py` lo rearma con su ropa.
3. `fabrica/web/junta.py PIEZAS SALIDA/una.glb postura.json` une todo, baja los brazos y aplica `retoques.json` (nariz, boca, mandíbula, cintura).
   Es el camino rápido para afinar: editar un número y volver a correr tarda dos segundos.
4. `web/una/` es el visor. Busca el modelo en `web/una/datos/`, que **no se sube**: los modelos de Epic no van a este repositorio público.
   `?v=rostro|medio|manos|pies|cuerpo&g=grados` elige la toma y `?c=x,y,z,distancia,grados` acerca la cámara a un punto.

La persona es original: no copia a nadie real. El cuerpo base siempre lleva su conjunto deportivo; no existe versión desnuda.

## Siguientes pasos

1. **Pelo:** hecho en mechones (ver «Cabello»); falta movimiento y más estilos.
2. **Piel:** mapa de relieve de poros y arrugas finas por zona, y brillo distinto en frente, nariz y mejillas.
3. **Ojos y boca:** lagrimal, pliegue del párpado y una sonrisa hecha a mano (la automática todavía sale forzada).
4. **Ropa:** prendas propias con caída, no las de la base.
5. **Botón «Belleza sintética»:** sortear recetas dentro de rangos que siempre salen bien (el «espacio de belleza» de Isla).
6. **Tu propio avatar:** crear el avatar de una persona a partir de sus fotos, con su permiso.

<!-- RLR · Ricardo López Reyero -->

### V5: huesos, vida y movimiento

| Pieza | Qué hace |
|---|---|
| `fabrica/web/cinco.py` | Arma el cuerpo con los 83 huesos, los músculos que corrigen los dobleces, los 52 gestos, la ropa y las guías del pelo |
| `fabrica/movimientos/biblioteca.py` y `tabla.txt` | Pasan las capturas de CMU a este esqueleto, con los pies plantados: 122 movimientos |
| `fabrica/movimientos/escala.py` | Subir, bajar y trepar: alarga la captura, cambia el tamaño de los escalones y pone una rama en cada apoyo |
| `fabrica/movimientos/acciones.py` | Escribe las 50 acciones del examen: qué toca, con qué mano, qué cara, a dónde mira |
| `web/cinco/mueve.js` | Mezcla movimientos, respira, parpadea, mira, y lleva manos y pies a su punto |
| `web/cinco/acciones.js`, `objetos.js` | Corren cada acción con sus objetos y, si toca, con otra persona |
| `web/cinco/vive.js` | Lo que hace sola cuando nadie le pide nada |
| `web/cinco/pagina.js` | Los controles |

    python3 fabrica/web/cinco.py PIEZAS GESTOS POSTURAS PEINADO.npz web/cinco/datos/
    python3 fabrica/movimientos/acciones.py

Lo medido y lo que falta está en [`docs/PROYECTO.md`](docs/PROYECTO.md), sección 12. Lo que dicen abajo V3 y V4 es historia: sus archivos ya no están en la página.

### El primer hombre: H1

Tiene su propio molde (otra cara, otro cuerpo, otra ropa, pelo corto), pero los mismos 83 huesos, los mismos 52 gestos y la misma malla que ellas: por eso hace los mismos 50 movimientos sin copiarlos.

| Paso | Con qué |
|---|---|
| Quién es: cara, cuerpo, piel, ojos, pelo | `fabrica/personas/H1.json` |
| Armarlo en Unreal | `fabrica/unreal/nueva/hombre.py` y luego `cuerpo_nuevo.sh` (cuerpo entero, 27 posturas, 52 gestos) |
| Darle la cara y el cuerpo de `/hombre/` sin tocar sus huesos ni sus gestos | `fabrica/hombre/cuerpo/amolda.py` (cuerpo) → `amolda_cara.py` (cara) → `amolda_piel.py` (piel). Lo que sale se guarda en el molde como `forma.npz` y `cara_piel*.png`, y no va al repositorio |
| Pasarlo a la página (45 s) | `python3 fabrica/web/arma_hombre.py H1.json MOLDE_HOMBRE MOLDE_MUJER DATOS DATOS/hombre/` |
| Su ropa | en `cinco.py`: playera, pantalón (cae derecho desde el muslo: `recta()`), camiseta de tirantes, short y tenis. «Sin camisa» lleva siempre short |
| Lo que en un movimiento cambia por ser él | `el=dict(…)` en su receta de `fabrica/movimientos/acciones.py` (hoy: la pared, más atrás, porque su espalda es más ancha) |

Las medidas de la fábrica están escritas sobre el molde de mujer. `de_ella` y `a_el` (`comun.py`) y `cuerpo.alto()` (`web/cinco/cuerpo.js`) las traducen a las suyas: no hay una segunda copia de nada.
Sin `forma.npz`, el torso se corrige en `torso_de_hombre()` (`cinco.py`): costillas y cintura anchas, abdomen plano, pecho sin pliegue abajo. La playera y la camiseta **cuelgan** del pecho (`cuelga()`), no van pegadas. Se revisa de frente, a 45° y de lado, y con el brazo arriba.

Pendiente: en «Saludar con beso en la mejilla» se queda a 6 cm.

### 7.1, la versión 7 de mujer (31 de diciembre de 2026)

La misma receta de M1 con lo aprendido en las 800. De cerca está en `/siete/`; se mueve en la página principal (`?quien=7.1`) y en la isla es `v71`.

| Qué cambió | Dónde |
|---|---|
| Rostro inventado, escogido de unos 70 retratos | `fabrica/mujer/siete/retratos7.py`, `retoque7.py` |
| Piel a 4096: cejas a su color, sin pestañas pintadas dobles ni manchas grises, con su poro | `fabrica/mujer/siete/limpia7.py` |
| Pelo más fino y con puntas aclaradas, algodón y crepé mate en vez de tela brillosa | `fabrica/mujer/siete/parches7.py` (lo usa `arma.py` si `elegido.json` dice `"version": 7`; M1 y H1 no cambian) |
| Luz de belleza, seis peinados, ocho conjuntos, gesto amable | `web/siete/index.html`, bloque `quien` |
| Rasgos, cuerpo y maquillaje · pelo y ojos de la que se mueve | `fabrica/mujer/siete/elegido.json` · `ficha.json` |

Para probar un ajuste sin rearmarla: `node fabrica/mujer/siete/prueba.cjs web SALIDA siete 'vista=cara' '{"hair":{"part":0.2}}'`.
Para rehacer la que se mueve: `mueve.py` con `siete/persona` y `siete/elegido.json`, luego `clona.py` con `siete/ficha.json` e `isla.py 7.1`.

Para verla dentro de Unreal, con su misma cara: `fabrica/unreal/siete/`, en este orden: `meta.py`, `amolda.py`, `mezcla_piel.py`, `viste.py` (sus ajustes van en `viste.json`), `luz.py`. Si la vista se queda en un cuadro viejo: `despierta.py` y `redibuja.sh`. `arma.py` junta las tres fotos (Unreal, página de cerca, isla) con su peso. Los archivos de Epic no van en el repositorio.

### Versión 9 de mujer (1 de enero de 2027)

Parte de lo que más gustó de la 6 (cuerpo, ropa y luz). Está de cerca en `/nueve/`; todavía no camina ni está en la isla.

| Qué | Dónde |
|---|---|
| Quién es: cara, cuerpo, pelo y maquillaje | `fabrica/mujer/nueve/elegido.json` · su cara y su piel, en `fabrica/mujer/nueve/persona/` |
| Ponerla en su página (el motor es el de `/siete/`, sin cambios) | `python3 fabrica/mujer/nueve/persona9.py fabrica/mujer/nueve/persona fabrica/mujer/nueve/elegido.json web/nueve` |
| Conjuntos, peinados y luz; `alto` sube la cámara porque es más alta | `web/nueve/index.html`, bloque `quien` |
| Probar ajustes de cara y cuerpo sin rearmarla | `fabrica/mujer/nueve/prueba9.cjs` |

### M1, la mujer hecha desde un retrato

Nace como H1: un retrato inventado (ninguna persona real) → cara en 3D → piel limpia. Tiene página de cerca en `/mujer/` y también camina, gesticula y entra a la isla (`v61`, la primera de la lista para escoger).

| Paso | Con qué |
| --- | --- |
| Quién es: cara, cuerpo, ropa y pelo de la página de cerca | `fabrica/mujer/elegido.json` · su cara y su piel, en `fabrica/mujer/persona/` |
| Limpiar la piel del retrato | `fabrica/mujer/limpia.py` |
| Armar `/mujer/` y revisarla | `python3 fabrica/hombre/arma.py PHOTOHUMAN fabrica/mujer/persona fabrica/mujer/elegido.json` · `fabrica/mujer/revisa.cjs` |
| Pasar su cara al molde que se mueve (con sus 52 gestos) | `python3 fabrica/mujer/mueve.py BASE fabrica/mujer/persona fabrica/mujer/elegido.json BARBA.png SALIDA` |
| Peinado, ojos y pelo de la que se mueve; armarla | `fabrica/mujer/ficha.json` · `python3 fabrica/web/clona.py fabrica/mujer/ficha.json SALIDA MOLDE DATOS/m1` |
| Pasarla a la isla | `python3 fabrica/web/isla.py M1 DATOS ISLA web/isla/2/` (busca `DATOS/v61`: una liga a `DATOS/m1`) y luego `isla.py junta` |
| Revisarla: fotos y las 50 acciones | `fabrica/web/mira.cjs` · `fabrica/web/acciones_todas.cjs` |

### La serie de hombres: H2 a H100

Con H1 son cien: de H1 a H50 para escoger y de H51 a H100 los que trabajan en la isla. Todos comparten su cuerpo, sus gestos y su ropa; de cada quien son la cara, la piel, los ojos, la barba y el peinado. Los retratos de los que salen son inventados: ninguno es nadie.

| Paso | Con qué |
|---|---|
| 1. Retratos inventados (FLUX.2 klein, 3 s cada uno) | `fabrica/hombre/serie/retratos.py` |
| 2. De retrato a cara en 3D y su piel (photohuman) | `fabrica/hombre/serie/personas.cjs` |
| 3. Que no parezcan hermanos: la forma se aleja del promedio y se quedan los 99 más distintos | `caracter.py`, `escoge.py` |
| 4. Los peinados: se sacan de Unreal y se ponen en la cabeza de H1 | `peinados.py`, `acomoda_pelo.py` |
| 5. Quién es cada uno | `fichas.py` |
| 6. Uno tras otro, hasta sus archivos de la isla (80 s cada uno, catorce a la vez) | `uno.sh CARPETA H2` |

Retratos, peinados y archivos de cada hombre se quedan en la computadora de trabajo y en el sitio, no en este repositorio (licencia de MetaHuman).

### Clonar y mejorar: hacer la siguiente mujer

Todas comparten cuerpo, huesos, ropa, posturas y movimientos. De cada una sólo se guarda lo suyo: cara, piel, ojos, pelo y gestos. Por eso
una nueva no repite el trabajo de la primera y sabe hacer todo desde que nace.

| Pieza | Qué hace |
|---|---|
| `fabrica/personas/5.2.json` | La ficha de una mujer: de qué caras inventadas viene, cuánto se movió cada zona, piel, ojos, pelo y sus medidas |
| `fabrica/unreal/nueva/mujeres.py` | El motor: `hijas()` parte de la última y prueba cuatro cambios chicos en las facciones y otro parentesco; `nota()` dice si superó a su madre |
| `fabrica/unreal/nueva/casting.sh` | Hace varias hijas, las fotografía y las califica |
| `fabrica/unreal/nueva/retrata.sh` | Prueba rápida: una foto por ficha. Para mujeres que no parezcan hermanas, las fichas salen de `distinta()` |
| `fabrica/unreal/nueva/hazla.sh` | Hace completa a la escogida: cara, 11 fotos de piel, 52 gestos y retratos |
| `fabrica/web/clona.py` | La pone sobre el molde y deja lista su carpeta |

    # en la máquina con Unreal, con las fichas al lado
    bash casting.sh 5.1.json 5.2.json 5.3 4        # abuela, madre, versión nueva, cuántas hijas
    bash hazla.sh 5.3.json                         # la ficha de la escogida
    # aquí
    python3 fabrica/web/clona.py fabrica/personas/5.3.json LO_DE_UNREAL MOLDE web/cinco/datos/v53

Luego se agrega su renglón en `PERSONAS` (`web/cinco/persona.js`).

**La regla es producir:** de cada tanda siempre sale una, la mejor. La nota sólo las ordena (qué tanto avanzó cada hija en la dirección en
que su madre superó a la abuela, y qué tan pareja quedó) y quién es más guapa se decide viendo las fotos. Ninguna zona se mueve más de
1.4 cm contra el molde. Tiempos medidos: 23 s por hija en el casting, 57 s la escogida en Unreal y 42 s aquí.
`MOLDE` son las piezas de la V5.1 (`cara`, `cuerpo`, `pelo0`, `pelo1`, `cara_pelo`, `posturas/` y `t/`), que no vienen en el repositorio.

### V4: sólo la cara

El cuerpo es el de la V3 y toda la ropa va en negro para que no distraiga. La cara parte otra vez de la primera de Unreal (`Tres_001`,
sin el moldeado de la V3, que ensanchaba y adelgazaba los labios) y se acerca a la referencia **dentro de Unreal**, con sus 81 puntos
de control: así la malla, la piel y los labios se mueven como una cara y no como una tela estirada.

1. `fabrica/unreal/v4/0_marcas.py` pasa lo medido en la referencia a esos 81 puntos; los pasos `1` a `6` crean la cara, la visten,
   oscurecen las cejas (grosor de la hebra en el propio peinado), dan una sonrisa leve y encuadran.
2. `7_giro.sh` toma la vuelta de 72 fotos que enseña el modo **Foto** (`web/cuatro/giro.js`).
3. `8_fotos_piel.py.t` toma 11 fotos con la cámara medida y `fabrica/web/hornea.py` las proyecta sobre la textura de la cara: el modo
   **3D** enseña la piel, las cejas y la luz que resolvió Unreal, con sólo una parte del relieve de la luz del navegador.
4. `fabrica/web/tres.py` arma el modelo; si en las piezas hay `cara_pelo.glb` (la cabeza sobre la que se peinó), mueve el cabello lo
   mismo que se movió la piel debajo.

Para rehacerla: `python3 fabrica/web/tres.py PIEZAS web/cuatro/datos/una.glb` y `python3 fabrica/web/hornea.py PIEZAS/cara.glb FOTOS web/cuatro/datos/t/cara_u.webp`.

### V3: cara de una referencia digital y ropero

1. `fabrica/web/ajusta_cara.py` mide 468 puntos en las fotos de referencia (persona inventada, no real) y calcula cuánto mover cada punto del molde; `moldea.py` lo aplica.
2. `fabrica/web/texturas.py` y `deportivo.py` preparan la piel. El cuerpo base siempre lleva conjunto deportivo.
3. `fabrica/web/tres.py` arma todo: cara, cuerpo, pelo (`ondas.py`) y la ropa (`ropero.py`), cortada con código a la medida del cuerpo.
4. `web/tres/persona.js` tiene los colores, las telas y la lista de conjuntos. Para agregar uno: la prenda en `tres.py` y su renglón en `persona.js`.

## Producir cientos: 300 mujeres (M2 a M301) y 300 hombres (H101 a H400)

Cada quien sale de un retrato inventado (de más de sesenta países; nadie es una persona real y todos son adultos) y lleva cinco cosas suyas: la cara con sus 52 gestos, su piel, **su iris** (dibujado fibra por fibra, trece colores), **uno de cien peinados** (cien de mujer y otros cien de hombre) y una de cuatro figuras. Todos son para escoger en la isla.

| Paso | Archivo |
|---|---|
| 1. Retratos (3 s cada uno) | `fabrica/mujer/serie/retratos.py` · `fabrica/hombre/serie/retratos300.py` |
| 2. De retrato a cara en 3D, en varios navegadores a la vez | `fabrica/serie/reparte.sh` |
| 3. Más carácter a cada cara, para que no parezcan hermanos | `fabrica/hombre/serie/caracter.py` |
| 4. Los peinados salen de Unreal una vez y se acomodan a la cabeza; las recetas dicen lado, largo, cuerpo y onda | `peinados.py`, `peinados300.py` · `fabrica/web/cien_peinados.py` |
| 5. Las fichas (peinado, colores, ojos, maquillaje o barba, figura) | `fabrica/mujer/serie/fichas.py` · `fabrica/hombre/serie/fichas300.py` |
| 6. De la ficha a sus archivos para la isla | `fabrica/mujer/serie/una.sh` · `fabrica/hombre/serie/uno.sh` |
| 7. Todas, de muchas en muchas | `fabrica/serie/hornea.sh` |
| 8. Su foto para el catálogo y la carpeta completa con sus paquetes | `fabrica/serie/minis.sh`, `fabrica/serie/junta.sh` |

### Versión 7 en serie: 300 mujeres (7.2 a 7.301) y 300 hombres (H401 a H700, que se llaman 7.1 a 7.300)

Lo mismo, con lo aprendido en la 7.1: la piel sale del mismo retrato y se limpia (`fabrica/mujer/siete/limpia7.py`: sin manchas ni luz pintada, la ceja del color de su pelo) y conserva su rojo (`SIETE=1` en `amolda_piel.py`). Todo está en `fabrica/serie/siete/`:

    python3 retratos.py m|h CARPETA DESDE HASTA      # un retrato inventado por renglón; siempre adultos, nadie es una persona real
    bash ../reparte.sh CARPETA 10 2                  # de retrato a cara en 3D
    python3 ../../hombre/serie/caracter.py CARPETA 1.15
    PELOS=… python3 fichas.py m|h CARPETA SALIDA     # lee buenas.txt: los retratos ya revisados
    bash hornea.sh 22 CARPETA…                       # todas, de 22 en 22; `una.sh CARPETA 7.2` hace sólo una
    ISLA=… bash junta.sh PUBLICADA SALIDA MUJERES HOMBRES   # lo ya publicado más lo nuevo, con su lista y sus paquetes de lejos
    bash fotos.sh CARPETA SALIDA ISLA 10                    # la foto de cada quien; sólo las que falten. Después, otra vez junta.sh

Los peinados de hombre y de mujer están en carpetas distintas (`PELOS`): con la equivocada el pelo queda caído. Al final se revisan todas las fotos a ojo; si alguien parpadeó, se borra su foto y se repite.

Las cabezas, los peinados y los gestos vienen de MetaHuman: no se guardan en este repositorio, sólo en el sitio.

## Producir en serie (de la 5.7 a la 5.100)

    python3 fabrica/unreal/nueva/cien.py fabrica/personas SALIDA/ 7 100      # inventa las fichas, todas distintas
    bash fabrica/unreal/nueva/serie.sh FICHAS/ MOLDE/ orden_cien.txt         # Unreal, una tras otra (1 minuto cada una); cada una se arma sola al salir
    bash fabrica/unreal/nueva/arma.sh FICHAS/ MOLDE/                         # rearma las que falten sin volver a Unreal

`touch alto` la detiene; al volver a correr sigue donde se quedó. Avance en `serie.log`. En piel morena, los labios toman el tono de su propia piel (`labios()` en `clona.py`).

## Pasar a la isla

Las mujeres **se hacen aquí** y la isla (isla.capitaltorreon.com/mundo) las lee sola de `avatar.capitaltorreon.com/isla/2/`. No hay que tocar la isla para agregar otra.

    bash fabrica/web/isla_todas.sh DATOS CARPETA_DEL_REPO_ISLA web/isla/2/ LISTAS      # sólo hace las nuevas, varias a la vez
    ISLA_GPU=1 AVATAR_DIR=web/isla/2 node CARPETA_DEL_REPO_ISLA/herramientas/estudio/minis.cjs      # la foto de cada una para la portada

- **De la 5.1 a la 5.50 son de visita** (se eligen en la portada; misma ropa, colores que no se repiten y ninguno parecido a la piel: `ropa_de`). **De la 5.51 en adelante trabajan en la isla** y llevan siempre uniforme, con franja, bordado y placa.
- Todas tienen el mismo cuerpo, así que va una sola vez: `cuerpo.glb`, `uniforme.glb` y `comun.json` (huesos y clips). De cada una sólo van su cabeza y su pelo: `v56.glb`, 2 MB.
- **Dos versiones de cada una**, con los mismos 82 huesos y los mismos 52 gestos: la completa (80 mil triángulos) y la `.ligera` (22 mil, 0.65 MB). La isla usa la completa con poca gente y la ligera en el gentío. Los topes, en `TOPES`.
- `lejos.0.glb`, `lejos.1.glb`…: las figuras de lejos, de 20 en 20. `gente.json`: la lista.
- **Los hombres** (`h1.glb`, `h2.glb`…) traen su propio cuerpo compartido (`cuerpo_h.glb`) y su `comun_h.json`: otras medidas y otro modo de andar. Se hacen con `isla.py comun_h` e `isla.py H1`. De `h1` a `h50` son de visita; de `h51` en adelante trabajan aquí y llevan `uniforme_h.glb`.
- Los modelos nacen de MetaHuman: `web/isla/` **no va al repositorio** y sólo la página de la isla puede leerlos (`web/_headers`).
- La isla usa sus propios clips de caminar y respirar; quien mueve dedos, ojos y boca es `gente/fino.js`, allá. Los 50 movimientos de la V5 se quedan en esta página.
