# RLR · Avatar versión B: receta de «ella» sobre piezas MetaHuman — Ricardo López Reyero
"""Persona sintética: los rasgos se escogen aquí, no salen de fotos ni imitan a nadie."""
_RLR = "Ricardo López Reyero"

R = dict(
    cara=dict(nariz_angosta=.27, puente_mm=3.5, punta_arriba_mm=1.0, labios_finos=.14, boca_ancha=.02, ojos=.09, rasgado_mm=.8,
              mandibula=.14, barbilla=.18, pomulos=.02, cuello=.05),
    gesto=dict(eyeBlinkLeft=.10, eyeBlinkRight=.10, eyeSquintLeft=.20, eyeSquintRight=.20, mouthSmileLeft=.32, mouthSmileRight=.32, browOuterUpLeft=.22, browOuterUpRight=.22, browInnerUp=.22),
    piel=dict(tono=(.850, .690, .600)),
    maquillaje=dict(labios=(.70, .42, .39), labios_fuerza=.70, rubor=.12, parpado=.35),
    pelo=dict(volumen=1.02, sube_mm=1, bajo_hombro=.13, desde=.045, raya=.012, abre=.058, atras=.016, ancho=.085, suelta_mm=45),
    postura=dict(brazo=22, antebrazo=14),
    piernas=dict(muslo=.93, pantorrilla=.92, tobillo=.22),
    tenis=dict(escala=.87),
    shorts=dict(z=.700, vuelo=.10),
    proporcion=dict(alarga=.06, cintura=.07),
    materiales={
        "top_shirt": dict(diffuse_color_1=[.60, .60, .59, 1], diffuse_color_2=[.66, .66, .65, 1], roughness=.80),
        "slacks": dict(diffuse_color_1=[.050, .085, .160, 1], diffuse_color_2=[.060, .100, .185, 1], roughness=.85),
        "runningshoes": dict(diffuse_color_1=[.75, .75, .75, 1], diffuse_color_2=[.80, .80, .80, 1]),
        "hair_m": dict(base_color=[.50, .325, .165, 1], root_darkening=.80, seed_variation=.20, anisotropy=.30, hair_roughness_floor=.62),
        "eyebrows": dict(base_color=[.075, .042, .021, 1]),
        "eyeLeft": dict(iris_color=[.13, .17, .11, 1], iris_dark=[.03, .035, .02, 1]),
        "eyeRight": dict(iris_color=[.13, .17, .11, 1], iris_dark=[.03, .035, .02, 1]),
    },
)
