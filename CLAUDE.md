<!-- RLR · Avatar — Ricardo López Reyero -->
# Avatar · cómo se trabaja aquí

Estudio de avatares 3D en el navegador (three.js, sin compilar), para avatar.capitaltorreon.com. Viene de Isla La Encantada.

## Reglas
1. **Personas sintéticas.** Ninguna receta parte de una persona real ni busca parecerse a una. El avatar de alguien sólo se hace con sus propias fotos y su permiso.
2. **Sin desnudos.** Por defecto, con ropa. El «cuerpo base» lleva un conjunto interior que es parte del modelo y no se quita: va también pintado en la piel. Ninguna vista vuelve transparente la ropa.
3. **Siempre adultos.**
4. **Se mide y se mira, no se estima.** Cada cambio de receta se construye y se fotografía (`fabrica/captura.cjs`) antes de darlo por bueno.
5. **De adentro hacia afuera.** Primero los huesos: una receta no se da por buena si la auditoría (`fabrica/anatomia.py`) marca algo «revisar». Luego músculo, grasa y, al final, piel y facciones.
6. **Ningún deslizador de cara pasa de 0.5** sin una foto que lo justifique.
7. El repositorio es público: ni llaves, ni `.env`, ni correos.
8. Todo lo que se baje: licencia verificada y anotada en `CREDITOS.md`.
9. Si algo cuesta dinero, primero se dice cuánto.
10. **Mira a los ojos.** Mientras se diseña o se ve de cerca a un avatar, ve de frente a quien lo está viendo: nunca de lado. Lo vigila `fabrica/mirada.cjs`.
11. **Sin tallas.** La ropa se acopla sola y perfecta a cualquier cuerpo —más busto, más alto, más chaparro—: nunca chica, nunca grande. En la Isla lo hace `web/mundo/js/gente/medida.js`.

## Estilo
- Español en nombres, comentarios y textos. Cada archivo empieza con `RLR · Avatar — Ricardo López Reyero` y dice para qué sirve y cómo se corre.
- 1 unidad = 1 metro.
- Con Ricardo: español sencillo, sin tecnicismos, primero el resultado.

## Publicar
Lo hace Ricardo desde su computadora (ver README). Sin probar en navegador no se publica.
