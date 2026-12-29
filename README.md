<!-- RLR · Avatar — Ricardo López Reyero -->
# Avatar · avatar.capitaltorreon.com

Estudio para crear y afinar avatares 3D. Nació de la fábrica de avatares de [Isla La Encantada](https://github.com/ricardolopezreyero/isla)
y vive aparte para poder llevar la calidad al punto que se busca; después se conecta de regreso para que cada persona cree el suyo.

| Qué | Dónde |
|---|---|
| La página (estudio 3D) | [`web/index.html`](web/index.html): three.js r188, sin compilar |
| Los modelos que se ven | `web/modelos/<nombre>.glb` (con ropa) y `<nombre>_base.glb` (cuerpo base) |
| La fábrica | [`fabrica/`](fabrica/): de una **receta** (números) sale el avatar completo en ~20 segundos |
| Las recetas | [`fabrica/recetas.py`](fabrica/recetas.py) |
| Licencias | [`CREDITOS.md`](CREDITOS.md) |
| Reglas | [`CLAUDE.md`](CLAUDE.md) |

## Cómo va (29-dic-2026)

| | |
|---|---|
| Receta anterior (`mujer`, como llegó de Isla) | ![antes](docs/img/01-receta-anterior.jpg) |
| Receta nueva (`ella`) | ![ahora](docs/img/02-ella-01.jpg) |
| Cuerpo base de `ella` | ![cuerpo base](docs/img/03-ella-01-cuerpo-base.jpg) |
| El estudio en el navegador | ![estudio](docs/img/04-estudio-web.jpg) |

**Lo que ya hay:** una mujer sintética (`ella`) con cara proporcionada, ropa, cuerpo base, seis gestos, parpadeo, y dos
movimientos (de pie y caminar). El estudio gira, acerca y cambia de atuendo con un botón.

**Lo que todavía no:** no se ve como una fotografía. La base humana gratuita (MakeHuman) llega a «videojuego bueno»: el pelo
es un casco de tarjetas, la piel es plana y la sonrisa es rígida. Ver «Siguientes pasos».

## Verlo en tu computadora

```bash
npx -y wrangler@latest dev --port 8788
```

y abrir http://localhost:8788. `?avatar=ella&atuendo=base&vista=rostro` abre directo en una vista.

## Publicar (crea el dominio la primera vez)

Desde la computadora de Ricardo, en la raíz del repositorio:

```bash
env -u CLOUDFLARE_API_TOKEN -u CLOUDFLARE_ACCOUNT_ID npx -y wrangler@latest deploy
```

`wrangler.jsonc` pide el dominio propio `avatar.capitaltorreon.com`; Cloudflare crea el DNS y el certificado solo, igual que con Isla.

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
(`prenda_interior` en `construye.py`). No existe una versión desnuda: ni malla ni textura.

## Siguientes pasos

1. **Pelo:** es lo que más delata. Cambiar las tarjetas de MakeHuman por pelo en mechones (tarjetas finas con varias capas).
2. **Piel:** mapa de relieve de poros y arrugas finas por zona, y brillo distinto en frente, nariz y mejillas.
3. **Ojos y boca:** párpados con grosor, lagrimal, dientes y una sonrisa hecha a mano en lugar de la mezcla automática.
4. **Ropa:** prendas propias con caída, no las de la base.
5. **Botón «Belleza sintética»:** sortear recetas dentro de rangos que siempre salen bien (el «espacio de belleza» de Isla).
6. **Tu propio avatar:** crear el avatar de una persona a partir de sus fotos, con su permiso.

<!-- RLR · Ricardo López Reyero -->
