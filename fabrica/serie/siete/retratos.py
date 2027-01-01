# RLR · Retratos inventados de la versión 7: 300 mujeres (7.2 a 7.301) y 300 hombres (H401 a H700) — Ricardo López Reyero
"""python3 retratos.py m|h CARPETA DESDE HASTA     deja CARPETA/r/NNNN.png y NNNN.json. Nadie es una persona real y todos son adultos.
Junta lo aprendido: la luz y la piel de la 7.1 (mate, pareja, pestañas separadas) y los países de ../../mujer/serie/retratos.py, para que no parezcan hermanos."""
_RLR = "Ricardo López Reyero"
import torch, os, json, random, sys
SEXO, D, A0, A1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(D + '/r', exist_ok=True)
sys.argv = ['x', D, '1', '1']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../mujer/serie'); from retratos import PAIS, FORMA2, OJOS2, NARIZ2, BOCA2
M = dict(FORMA=["slender delicate oval face with a small softly pointed chin", "refined heart-shaped face with a slim jaw", "sculpted narrow face with high cheekbones and slightly hollow cheeks", "petite harmonious V-line face", "diamond face with striking cheekbones", "long elegant aristocratic face", "soft youthful-adult rounded face with a delicate chin", "softly square face with an elegant defined jaw", "slim angular face with a crisp narrow jaw"],
         OJOS=["very large almond eyes, gently upturned", "big luminous wide-set almond eyes", "large softly hooded siren eyes", "huge round doe eyes", "strongly upturned feline eyes", "deep-set intense eyes", "long narrow almond eyes", "big slightly droopy romantic eyes"],
         NARIZ=["small narrow straight nose with a refined tip", "petite slender nose with a subtly upturned tip", "thin straight Grecian nose", "short softly rounded nose", "softly wide beautiful nose", "elegant nose with a soft high bridge", "tiny button nose"],
         BOCA=["full plump lips with a crisp cupid's bow", "voluminous heart-shaped lips, small mouth width", "fuller lower lip, medium mouth", "wide generous mouth with full lips", "medium natural lips, softly curved", "very plump pouty lips"],
         CEJA=["full feathered brushed-up eyebrows, softly arched", "straight full natural eyebrows, slightly lifted tails", "high arched eyebrows", "thin softly arched eyebrows", "long low natural eyebrows"], POM=["high sculpted cheekbones", "soft subtle cheekbones", "round apple cheeks"], EDAD=[23, 24, 25, 26, 27, 28, 29, 30, 32, 34, 36])
H = dict(FORMA=["wide angular square jaw", "lean face with sharp hollow cheeks", "strong rectangular face with a heavy chin", "slim oval face with a refined jaw", "diamond face with razor cheekbones", "broad strong face with a dimpled chin", "long aristocratic face", "compact face with a short powerful jaw", "softly rounded friendly face with a firm jaw"],
         OJOS=["deep-set intense eyes", "large expressive almond eyes", "narrow piercing eyes", "wide-set friendly eyes", "hooded smoldering eyes", "slightly downturned soulful eyes", "upturned sharp eyes", "big luminous eyes"],
         NARIZ=["straight Grecian nose", "strong nose with a slight bump", "short straight nose", "long narrow nose", "slightly broad masculine nose", "aquiline nose", "refined nose with a rounded tip"],
         BOCA=["full sculpted lips", "medium firm lips", "thin defined lips", "full lower lip", "wide mouth with a cupid's bow", "wide straight mouth"],
         CEJA=["thick straight eyebrows", "heavy low eyebrows", "arched natural eyebrows", "medium natural eyebrows", "bushy dark eyebrows"], POM=["high sculpted cheekbones", "subtle cheekbones", "prominent angular cheekbones"], EDAD=[24, 25, 26, 27, 28, 29, 30, 32, 34, 36, 38])
VARON = {'Filipina': 'Filipino', 'Mexican norteña': 'Northern Mexican'}; L = M if SEXO == 'm' else H


def saca(k):
    a = random.Random(f'RLR-v7-{SEXO}-{k}'); n, piel, o, f = PAIS[(k * 37) % len(PAIS)]; c = lambda q, p: L[q][(k * p + k // len(L[q])) % len(L[q])]
    return dict(k=k, familia=f, quien=f"{n if SEXO == 'm' else VARON.get(n, n)} {'woman' if SEXO == 'm' else 'man'}, {piel} skin", edad=a.choice(L['EDAD']), ojo=a.choice(o.split('|')), rasgos=[c('FORMA', 2), c('OJOS', 3), c('NARIZ', 3), c('BOCA', 5), a.choice(L['POM']), a.choice(L['CEJA'])])


def texto(x):
    g = x['rasgos']; m = SEXO == 'm'
    return (f"{g[0]}, {g[1]}, {g[2]}, {g[3]}. High-end luxury {'cosmetics' if m else 'fragrance'} campaign close-up, straight-on head and neck shot of one adult {x['quien']}, {x['edad']} years old, {'breathtakingly gorgeous, extraordinary rare beauty' if m else 'strikingly handsome, magnetic masculine beauty'}, an ordinary private person with a completely new unknown face. {g[0]}, {g[1]} with striking {x['ojo']} irises, {g[2]}, {g[3]}, {g[4]}, {g[5]}, small ears flat against the head. "
            + ("All hair pulled back tightly in a low bun, whole forehead, both temples and both ears visible, no loose hair on the face. Soft natural makeup, delicate separate eyelashes, soft satin lips. " if m else "Completely clean-shaven, no beard, no moustache, no stubble. Very short hair fully off the forehead, whole forehead, both temples and both ears visible. ")
            + "Completely matte flawless even skin with very fine pores, no shine, no moles, no freckles, no blemishes, no wrinkles. Neutral serene closed-mouth expression with the faintest hint of a smile, eyes open looking straight into the camera, head perfectly level. Perfectly flat even soft studio light from the front, no shadows, no specular highlights, plain light grey background, black crew-neck t-shirt, photorealistic, 100mm lens, tack sharp.")


if __name__ == '__main__':
    from diffusers import Flux2KleinPipeline
    p = Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B', torch_dtype=torch.bfloat16).to('cuda'); p.set_progress_bar_config(disable=True)
    for k in range(A0, A1 + 1):
        s = f"{D}/r/{k}.png"; x = saca(k)
        if os.path.exists(s[:-4] + '.json'): continue
        p(prompt=texto(x), height=1536, width=1152, num_inference_steps=4, guidance_scale=1.0, generator=torch.Generator('cuda').manual_seed(170000 + k)).images[0].save(s); json.dump(x, open(s[:-4] + '.json', 'w'), ensure_ascii=False)
    print('FIN', flush=True)
