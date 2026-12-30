# RLR · Recetas de las tres mujeres. Personas inventadas: no son retrato de nadie real — Ricardo López Reyero
import unreal
_RLR = "Ricardo López Reyero"
def col(r, g, b): return unreal.LinearColor(r, g, b, 1.0)
U = unreal
UNA = dict(
    base='Vivian',
    cara=dict(mandibula=(-.55, 0, .16), angulo=(-.45, 0, .1), angulo_bajo=(-.42, 0, .1), mandibula_frente=(-.6, .03, .05), menton_lado=(-.42, .05, -.02), mejilla_baja=(-.45, 0, 0),
              pomulo=(.1, .1, .18), pomulo_lado=(.06, 0, .12), mejilla=(-.08, 0, .02), aleta=(-.2, -.05, .03), nariz_lado=(-.09, 0, 0), nariz_punta=(0, -.06, .14), nariz_base=(0, 0, .08),
              ojo_fuera=(.12, 0, .14), parpado=(0, .02, .13), parpado_fuera=(.03, 0, .12), parpado_dentro=(0, .01, .08), parpado_bajo=(0, 0, -.05),
              ceja_dentro=(.05, 0, .03), ceja_medio=(0, 0, .02), ceja_fuera=(.03, 0, -.08),
              arco=(.02, .07, .09), labio_sup=(0, .07, .06), labio_inf=(0, .09, -.1), labio_inf_lado=(.04, .05, -.05), comisura=(.04, 0, .1), menton=(0, .1, -.08), menton_bajo=(0, .05, -.06)),
    cuerpo={'Height': 175.0, 'Inseam': 84.0, 'Waist': 60.0, 'High Hip': 74.0, 'Hip': 92.0, 'Chest': 87.0, 'Underbust': 70.0, 'Thigh': 51.0, 'Knee': 34.0, 'Calf': 34.5, 'Bicep': 25.5, 'Forearm': 22.0, 'Wrist': 14.6,
            'Neck': 31.2, 'Neck Length': 11.0, 'Across Shoulder': 31.0, 'Fat': -1.1, 'Muscularity': .75, 'Masculine/Feminine': 1.2},
    piel=dict(u=.17, v=.38, roughness=1.0), pecas=dict(density=.25, strength=.12, saturation=.5),
    ojos=dict(iris=dict(primary_color_u=.3, primary_color_v=.45, global_saturation=1.3), pupil=dict(dilation=1.05)),
    maquillaje=dict(eyes=dict(type=U.MetaHumanCharacterEyeMakeupType.THIN_LINER, primary_color=col(.03, .018, .012), opacity=.55, roughness=.7, metalness=0.0),
                    blush=dict(type=U.MetaHumanCharacterBlushMakeupType.HIGH_CURVE, color=col(.55, .16, .11), intensity=.08, roughness=.6),
                    lips=dict(type=U.MetaHumanCharacterLipsMakeupType.NATURAL, color=col(.42, .12, .105), opacity=.45, roughness=.35, metalness=0.0),
                    foundation=dict(apply_foundation=True, intensity=.12, concealer=.22, roughness=.6)),
    pelo=dict(corte='L_Straight', Melanin=.36, Redness=.3, Roughness=.34), cejas=dict(corte='M_Natural', Melanin=.6, Redness=.3), pestanas=dict(corte='L_Curl', Melanin=.95),
    ropa=dict(PrimaryColorShirt=col(.85, .85, .84), PrimaryColorShort=col(.05, .09, .2)))
# TRES: persona digital creada por Ricardo con un generador de imágenes (no es nadie real). Parte del mismo molde de UNA.

_clona = lambda d: {k: _clona(v) for k, v in d.items()} if isinstance(d, dict) else d
TRES = _clona(UNA)
TRES['cara'].update(mandibula=(-.3, 0, .1), angulo=(-.2, 0, .05), angulo_bajo=(-.2, 0, .05), mandibula_frente=(-.35, .03, .02), menton_lado=(-.2, .05, -.02), mejilla_baja=(-.25, 0, 0), arco=(.02, .02, .03), labio_sup=(0, .02, .0), labio_inf=(0, .04, .0), comisura=(.12, 0, .1))
TRES['piel'] = dict(u=.30, v=.45, roughness=1.0)
TRES['ojos'] = dict(iris=dict(primary_color_u=.42, primary_color_v=.4, global_saturation=1.05), pupil=dict(dilation=1.1))
TRES['maquillaje']['lips'].update(color=col(.46, .17, .14), opacity=.35)
TRES['pelo'] = dict(corte='L_MessyClumps', Melanin=.78, Redness=.32, Roughness=.32)
TRES['cejas'] = dict(corte='M_Full', Melanin=.86, Redness=.25)
# CUATRO: mismo molde de TRES; la cara se acerca a la referencia digital de Ricardo con los puntos de control de Unreal
CUATRO = _clona(TRES)
CUATRO['pelo'] = dict(corte='L_Straight', Melanin=.80, Redness=.30, Roughness=.30); CUATRO['cejas'] = dict(corte='M_Dense', Melanin=.93, Redness=.2)
CUATRO['pestanas'] = dict(corte='L_Curl', Melanin=1.0)
CUATRO['piel'] = dict(u=.36, v=.42, roughness=1.02); CUATRO['pecas'] = dict(density=0., strength=0., saturation=0.)
CUATRO['ojos'] = dict(iris=dict(primary_color_u=.62, primary_color_v=.45, global_saturation=.95), pupil=dict(dilation=1.1))
CUATRO['cejas'] = dict(corte='M_Full', Melanin=1.0, Redness=.12)
CUATRO['maquillaje']['eyes'].update(opacity=.7); CUATRO['maquillaje']['lips'].update(color=col(.50, .19, .15), opacity=.38)

CUATRO['ojos'] = dict(iris=dict(primary_color_u=.42, primary_color_v=.4, global_saturation=1.1, global_tint=col(1.55, .98, .55)), pupil=dict(dilation=1.1))
CUATRO['ropa'] = dict(PrimaryColorShirt=col(.012, .012, .013), PrimaryColorShort=col(.012, .012, .013))
CUATRO['pelo'] = dict(corte='L_Straight', Melanin=.74, Redness=.34, Roughness=.42)
CUATRO['pelo'].update(Melanin=.80)
