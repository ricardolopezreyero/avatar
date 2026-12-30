<!-- RLR · Avatar — Ricardo López Reyero -->
# Candidatos: otras formas de hacer a la persona

Aquí se guarda lo que se trae de fuera para compararlo con lo hecho en este repositorio. Nada de aquí sustituye a la
fábrica: las dos versiones conviven y se ven lado a lado en `web/comparar.html`.

## Qué se buscó (diciembre de 2026)

Se buscó en GitHub un humano 3D realista que ya corra en three.js. Lo encontrado cae en tres grupos:

| Grupo | Ejemplos | Qué tan real se ve | Por qué sí o por qué no |
|---|---|---|---|
| **MetaHuman (Epic Games) convertido a GLB** | `creategamecharacters/metahuman-to-glb`, `Telegamez/mh-to-glb-anim-pipe` | El más alto que hay gratis: piel, ojos, pelo y tela de estudio de cine | Es el candidato. La persona se diseña en Unreal Engine (programa de escritorio), no en la web |
| Generadores sobre MakeHuman | `memoriesrohit/avatar-studio`, `kblood/CharacterCreator`, `olatunde85/3d-gen`, `ffunch/vrm-avatar-maker` | Igual que nuestra versión A | Parten del mismo maniquí que ya usamos: mismo techo |
| Avatares de asistente parlante | `met4citizen/TalkingHead` | Estilo caricatura (Ready Player Me) | No es realismo |

## Candidato traído: `metahuman-to-glb`

- Origen: <https://github.com/creategamecharacters/metahuman-to-glb>, commit `b08e91a` (15 dic 2026). Demostración
  pública de sus autores: <https://creategamecharacters.github.io/metahuman-to-glb/>.
- En `metahuman-to-glb/` está su código (licencia MIT): los guiones que sacan un MetaHuman de Unreal Engine 5.7, lo pasan
  por Blender y lo dejan como GLB con 51 gestos de cara. No se copiaron los archivos de referencia pesados ni los modelos.
- En `web/b/` está su visor (MIT) y la página de la **versión B**.
- **Los modelos no están en este repositorio.** La versión B los pide a la página pública de sus autores. Dos razones:
  cada modelo pesa de 40 a 80 MB (el alojamiento de la página admite 25 MB por archivo) y los personajes son contenido de
  Epic Games, que se rige por la licencia de Unreal Engine y no por la MIT del repositorio.

## Antes de irse por la versión B, hay que saber

1. **Licencia.** MetaHuman es gratis mientras el negocio ingrese menos de un millón de dólares al año, y desde junio de
   2025 Epic permite usarlos fuera de Unreal. Falta leer el contrato vigente (<https://www.unrealengine.com/eula/unreal>
   y <https://www.metahuman.com/license>) para confirmar que se pueden publicar en una página web propia. Ada, Taro, Bo y
   Bruce son personajes de muestra de Epic: para el producto habría que crear los propios con una cuenta propia.
2. **Dónde se crea la persona.** En MetaHuman Creator, dentro de Unreal Engine, en una computadora con buena tarjeta de
   video. No hay forma de que un visitante cree su avatar MetaHuman desde la página: se tendrían personas hechas de
   antemano (por ejemplo, un catálogo), no un creador en línea.
3. **Peso.** Hay que bajar cada modelo de 50 MB a menos de 25 MB (texturas más chicas) para alojarlo aquí.
4. **Lo que hoy no trae** (los personajes de muestra). Viene en pose de brazos abiertos, sin caminar ni estar de pie, y sin «cuerpo base».
