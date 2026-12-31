<!-- RLR · Avatar — Ricardo López Reyero -->
# Créditos y licencias

| Pieza | Origen | Licencia | Dónde queda |
|---|---|---|---|
| Cuerpo, esqueleto, piel, ojos, pelo, cejas, pestañas, dientes y ropa de los avatares | **MakeHuman** (paquete `makehuman-data` 1.1.1 del archivo de Ubuntu), <http://www.makehumancommunity.org> | **CC0** (los assets y lo que se exporta con ellos) | dentro de `web/modelos/*.glb`, modificado por la fábrica |
| Herramienta que arma el cuerpo | **MPFB 2**, <https://github.com/makehumancommunity/mpfb2> | GPLv3 (sólo se ejecuta al construir; no se copia ningún archivo suyo al repositorio) | no se redistribuye |
| Movimientos «de pie» y «caminar» | **Microsoft Rocketbox Avatar Library**, <https://github.com/microsoft/Microsoft-Rocketbox>, Copyright (c) 2020 Microsoft | **MIT** | `fabrica/clips/*.glb` (personajes de Isla descomprimidos) y los clips dentro de `web/modelos/*.glb` |
| Motor 3D | **three.js** r188, <https://threejs.org> | MIT (`web/lib/three/LICENSE`) | `web/lib/three/` |
| Versión B (candidata): visor y guiones de conversión | **metahuman-to-glb**, <https://github.com/creategamecharacters/metahuman-to-glb> | **MIT** (`web/b/LICENSE`, `candidatos/metahuman-to-glb/LICENSE`) | `web/b/visor.js`, `candidatos/metahuman-to-glb/` |
| Versión B (candidata): los personajes Ada, Taro, Bo y Bruce | **MetaHuman**, Epic Games, vía la demostración pública de metahuman-to-glb | Licencia de Unreal Engine / MetaHuman (**pendiente de confirmar** para uso propio) | **no se copian**: la página los pide a sus autores |
| V2: cuerpo, cara, pelo, ropa y pieles, hechos con MetaHuman Creator y retocados aquí | **MetaHuman**, Epic Games (Unreal Engine 5.8) | Licencia de Unreal Engine / MetaHuman. Publicada por decisión de Ricardo el 30 de diciembre de 2026; **falta leer el contrato completo** | sólo en avatar.capitaltorreon.com; **no** en este repositorio |
| Movimientos del cuerpo (`web/movimientos/clips.bin`) | **CMU Graphics Lab Motion Capture Database**, <http://mocap.cs.cmu.edu>; conversión a BVH de Bruce Hahne, copia `una-dinosauria/cmu-mocap` (commit `09a07f54`). Adaptados aquí a este esqueleto | Libre para investigación y uso comercial, también dentro de productos; no se pueden revender los datos solos. The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217 | sí, ya adaptados |
| V4 y V5.1 a V5.6: cuerpo, cara, pelo, pieles y fotos, hechos con MetaHuman Creator y retocados aquí | **MetaHuman**, Epic Games (Unreal Engine 5.8) | Licencia de Unreal Engine / MetaHuman. Publicada por decisión de Ricardo el 30 de diciembre de 2026; **falta leer el contrato completo** | sólo en avatar.capitaltorreon.com; **no** en este repositorio |
| V3: cuerpo, cara, pelo y pieles, hechos con MetaHuman Creator y retocados aquí | **MetaHuman**, Epic Games (Unreal Engine 5.8) | Licencia de Unreal Engine / MetaHuman. Publicada por decisión de Ricardo el 30 de diciembre de 2026; **falta leer el contrato completo** | sólo en avatar.capitaltorreon.com; **no** en este repositorio |
| V3 y V4: ropa, calzado y forma de la cara | Hechos aquí con código; la cara sigue tres imágenes de una persona creada digitalmente por Ricardo | Propio |
| Blender como módulo de Python (`bpy`) | <https://www.blender.org> | GPL (sólo se ejecuta al construir) | no se redistribuye |

Hechos aquí por código: texturas de iris, relieve fino de piel, tinte de pelo y de ropa, maquillaje, el conjunto interior del
cuerpo base, los gestos y la página.

Ningún avatar parte de fotos ni de una persona real.

## H1 de cerca (`web/hombre/`)

Este hombre no existe: su retrato lo inventó una máquina y no se parte de la foto de nadie. Todo lo de esta carpeta **sí puede ir en un repositorio público**; no trae nada de MetaHuman.

| Qué | De dónde | Licencia |
|---|---|---|
| El motor que lo dibuja (piel, ojos, pelo, tela, vida), ropa y texturas de piel, ojos y tela | [photohuman](https://github.com/super3/photohuman) de Shawn Wilkinson, copia ad94dd9; sólo lo que se usa, con una línea cambiada en `src/people.js` | MIT (`web/hombre/motor/LICENSE`) |
| La malla de cabeza y cuerpo y sus gestos | [Google GNM v4](https://github.com/google/GNM); la lengua, de Salvador Medina | Apache 2.0 (`web/hombre/motor/licencias/GNM.txt`) y MIT |
| La tela que se mueve | [three-drape](https://github.com/serdarozturk/three-drape) y [NeDO](https://github.com/zhojyu/nedo) | Apache 2.0 |
| La luz de estudio | [Poly Haven](https://polyhaven.com) | CC0 |
| La forma del cuerpo de H1 (torso, brazos, piernas, manos y pies) | [MakeHuman](https://github.com/makehumancommunity/makehuman) | CC0 |
| El relieve fino de la piel, leído de fotos inventadas | [Marigold Normals](https://huggingface.co/prs-eth/marigold-normals-v1-1) | OpenRAIL++ |
| El retrato inventado del que salió la cara, y las fotos inventadas de la piel del cuerpo | [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) | Apache 2.0 |

Los avisos completos de cada pieza vienen en `web/hombre/motor/CREDITS.md` y deben acompañar a las copias.

## Texto de la licencia MIT de Rocketbox (debe acompañar a las copias)

```
MIT License

Copyright (c) 2020 Microsoft

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
