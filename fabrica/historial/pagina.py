# RLR · Avatar: escribe la página /historial/ con todas las versiones, de la primera a la última — Ricardo López Reyero
#   python3 pagina.py      (una versión nueva = un renglón más en V; las fotos las hace arma.py)
_RLR = "Ricardo López Reyero"
V = [('1', 'Versión 1', '29 de diciembre de 2026', 'La primera: hecha desde cero con código.', '/historial/1/', 'Verla en 3D'),
     ('2', 'Versión 2', '30 de diciembre de 2026', 'Un cuerpo y una piel mucho más reales.', '/historial/2/', 'Verla en 3D'),
     ('3', 'Versión 3', '30 de diciembre de 2026', 'Tu diseño original, con seis cambios de ropa.', '/historial/3/', 'Verla en 3D'),
     ('4', 'Versión 4', '30 de diciembre de 2026', 'La misma, con la cara mejorada.', '/historial/4/', 'Verla en 3D'),
     ('5', 'Versión 5', '30 de diciembre de 2026', 'Empieza a moverse: huesos, gestos de cara y 50 acciones.', '/historial/5/?quien=5.2', 'Verla en 3D'),
     ('5-hombre', 'Primer hombre', '31 de diciembre de 2026', 'El primer hombre, con los mismos movimientos de la 5.', '/historial/5/?quien=H1', 'Verlo en 3D'),
     ('5-hombre-de-cerca', 'El hombre, de cerca', '31 de diciembre de 2026', 'Cara, piel, barba y cuerpo nuevos, para verlo de cerca.', '/hombre/', 'Verlo en 3D'),
     ('6', 'Versión 6', '31 de diciembre de 2026', 'Mujer nueva, con todo lo aprendido en el hombre.', '/mujer/', 'Verla en 3D'),
     ('7', 'Versión 7', '1 de enero de 2027', 'Otro rostro, mejor pelo y mejores ojos. De aquí salieron 300 mujeres y 300 hombres.', '/siete/', 'Verla en 3D'),
     ('8-mujer', 'Versión 8', '1 de enero de 2027', 'La ligera, para la Isla: pesa poco y la usan todas las personas de allá.', 'https://isla.capitaltorreon.com/', 'Verla en la Isla'),
     ('8-hombre', 'Versión 8, hombre', '1 de enero de 2027', 'El hombre con el acabado de la 8.', 'https://isla.capitaltorreon.com/', 'Verlo en la Isla'),
     ('9', 'Versión 9', '1 de enero de 2027', 'La nueva. Parte de la 6: cuerpo más alto y estilizado, cara más fina, pelo castaño con puntas claras y ropa que le ajusta.', '/nueve/', 'Verla en 3D')]
T = [('1', '55', '6', '9.5 MB'), ('2', 'No se mueve', 'No', '14.3 MB'), ('3', 'No se mueve', 'No', '20.0 MB'), ('4', 'No se mueve', 'No', '26.5 MB'), ('5', '83', '52', '27.7 MB'), ('6', '83', '52', '22.6 MB'), ('7', '83', '52', '23.6 MB'), ('8', '82', '52', '2 MB por persona'), ('9', '16, de cerca', '68', '24.5 MB')]
foto = lambda a, alt, w, h, i: f'<img src="/historial/fotos/{a}.webp" width="{w}" height="{h}" alt="{alt}"{"" if i < 1 else " loading=lazy"}>'
baja = lambda a: f'<a class="b" href="/historial/fotos/{a}.jpg" download="{a}.jpg">Descargar imagen</a>'
S = ''.join(f'''
<article id="v{i}"><h2>{n}</h2><p class="d">{d}</p><p>{t}</p>{foto("avatar-version-" + i, n + ": de cuerpo entero y de cerca", 1440, 960, k)}
<p class="bs"><a class="b p" href="{u}">{r}</a>{baja("avatar-version-" + i)}</p></article>''' for k, (i, n, d, t, u, r) in enumerate(V))
F = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in T)
open('/tmp/avatar-publica/x/web/historial/index.html', 'w').write(f'''<!doctype html>
<!-- RLR · Avatar: el historial, todas las versiones de la primera a la última. La escribe fabrica/historial/pagina.py — Ricardo López Reyero -->
<html lang="es"><head><meta charset="utf-8"><title>Historial · Avatar</title><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/icono-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="/icono-180.png"><meta name="robots" content="noindex">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><style>
*{{box-sizing:border-box}}body{{margin:0;background:#20272d;color:#f4f2ed;color-scheme:dark;font:17px/1.5 system-ui,sans-serif}}
main,header{{max-width:1000px;margin:0 auto;padding:0 20px}}header{{padding-top:max(20px,env(safe-area-inset-top))}}a{{color:inherit;text-underline-offset:4px}}header a{{display:inline-flex;align-items:center;min-height:44px}}
h1{{font-size:clamp(32px,6vw,48px);line-height:1.1;margin:12px 0 8px}}h2{{font-size:28px;line-height:1.2;margin:0}}p{{margin:6px 0 0;max-width:62ch}}.d{{color:#b9c3ca}}
article,section{{padding:40px 0;border-top:1px solid #46525b}}header+main>:first-child{{margin-top:32px}}img{{display:block;width:100%;height:auto;margin-top:18px;border-radius:10px;background:#2c343b}}
.bs{{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px;max-width:none}}.b{{display:inline-flex;align-items:center;min-height:48px;padding:0 20px;border-radius:24px;background:#11161a;text-decoration:none}}.p{{background:#f2b35b;color:#241a0b;font-weight:600}}.b:hover{{filter:brightness(1.15)}}:focus-visible{{outline:3px solid #8cc4f2;outline-offset:3px}}
.r{{overflow-x:auto;margin-top:18px}}.r img{{min-width:900px;margin:0}}table{{border-collapse:collapse;width:100%;min-width:520px;font-variant-numeric:tabular-nums}}th,td{{text-align:left;padding:10px 14px 10px 0;border-bottom:1px solid #46525b}}thead th{{color:#b9c3ca;font-weight:500}}h3{{font-size:20px;margin:32px 0 0}}#h img{{max-width:640px}}
</style></head><body><header><a href="/">← Avatar</a><h1>Historial</h1><p>Todas las versiones, de la primera a la última. <a href="#comparacion">Ir a la comparación</a></p></header><main>{S}
<section id="comparacion"><h2>Comparación</h2><p>La misma vista de cada versión: de cerca arriba, de cuerpo entero abajo.</p>
<h3>Mujeres</h3><div class="r" tabindex="0" role="region" aria-label="Comparación de mujeres">{foto("avatar-comparacion-mujeres", "Las nueve versiones de mujer, una junto a otra", 4320, 1350, 9)}</div><p class="bs">{baja("avatar-comparacion-mujeres")}</p>
<h3>Hombres</h3><div id="h">{foto("avatar-comparacion-hombres", "Las tres versiones de hombre, una junto a otra", 1440, 1350, 9)}</div><p class="bs">{baja("avatar-comparacion-hombres")}</p>
<h3>En números</h3><div class="r" tabindex="0" role="region" aria-label="Comparación en números"><table><thead><tr><th scope="col">Versión</th><th scope="col">Huesos</th><th scope="col">Gestos de cara</th><th scope="col">Lo que se baja</th></tr></thead><tbody>{F}</tbody></table></div>
<p class="d">Lo que se baja es su página completa; en la 8, sólo la persona, porque es ligera para que quepan muchas a la vez en la Isla. Los huesos y gestos de la 6 y la 7 son los de su versión que camina. La 9 por ahora sólo está de cerca: respira, parpadea y te mira, pero todavía no camina.</p></section></main></body></html>
''')
