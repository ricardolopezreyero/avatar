RLR · Isla La Encantada — Ricardo López Reyero

# El cuerpo de H1

Un atleta natural de 1.83 m con la misma cabeza aprobada. Los datos ya hechos viven en `web/hombre/motor/assets/`; estos programas son la receta.

Orden (en una carpeta de trabajo con todos juntos):

1. `forma.py` — proporción y músculo sobre la malla libre de MakeHuman (CC0), pegada al cuello de la cabeza.
2. `denso.py`, `relieve.py` — detalle del torso, brazos y piernas.
3. `pies.py`, `gmanos.py` — manos y pies densos; cinco dedos separados.
4. `detalle.py` — relieve fino a partir de fotos inventadas (`fotos` se generan en la máquina con FLUX.2 klein; la forma sale de Marigold).
5. `final.py` — 20 uñas con cuerpo propio, huesos, y el archivo único `human.bin`.
6. `mapas.py 2048` y `mapas.py 4096` — color y relieve de la piel. El de 4096 sólo se baja al acercarse.
7. `ropa.py PHOTOHUMAN SALIDA` — reajusta short, pantalones y prendas de arriba.
8. `../arma.py` junta todo y aplica `../parches.py` al motor.

Se revisa con `cap.cjs`. El cuerpo trae un bóxer liso pintado en la piel que no se puede quitar, y sin camisa siempre va con short.

La cara no se toca: los puntos arriba de 1.55 m (barbilla para arriba) son los mismos que en `f25af45`.
