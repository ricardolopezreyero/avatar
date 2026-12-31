# RLR · Retratos inventados para la segunda serie de hombres, H101 a H400 — Ricardo López Reyero
"""python3 retratos300.py CARPETA DESDE HASTA     (números del 501 en adelante) deja CARPETA/r/NNN.png y NNN.json. Ninguno es una persona real y todos son adultos.
Los países, la piel y el color de ojos son los mismos del lote de mujeres (../../mujer/serie/retratos.py); aquí cambian los rasgos."""
_RLR = "Ricardo López Reyero"
import torch, os, json, random, sys
from diffusers import Flux2KleinPipeline
D, A0, A1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(D + '/r', exist_ok=True); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../mujer/serie'); from retratos import PAIS
FORMA = ["wide angular square jaw","lean face with sharp hollow cheeks","strong rectangular face with a heavy chin","slim oval face with a refined jaw","diamond face with razor cheekbones","broad strong face with a dimpled chin","long aristocratic face","compact face with a short powerful jaw"]
OJOS = ["deep-set intense eyes","large expressive almond eyes","narrow piercing eyes","wide-set friendly eyes","hooded smoldering eyes","slightly downturned soulful eyes","upturned sharp eyes"]
NARIZ = ["straight Grecian nose","strong nose with a slight bump","short straight nose","long narrow nose","slightly broad masculine nose","aquiline nose","refined nose with a rounded tip"]
BOCA = ["full sculpted lips","medium firm lips","thin defined lips","full lower lip","wide mouth with a cupid's bow","wide straight mouth"]
CEJA = ["thick straight eyebrows","heavy low eyebrows","arched natural eyebrows","medium natural eyebrows","bushy dark eyebrows"]; POM = ["high sculpted cheekbones","subtle cheekbones","prominent angular cheekbones"]
VARON = {'Filipina': 'Filipino', 'Mexican norteña': 'Northern Mexican'}


def saca(k):
    a = random.Random(f'RLR-hombre3-{k}'); n, piel, o, f = PAIS[(k * 37) % len(PAIS)]; g = tuple(x[(k * p + k // len(x)) % len(x)] for x, p in ((FORMA, 3), (OJOS, 5), (NARIZ, 3), (BOCA, 5))) + (a.choice(POM), a.choice(CEJA))
    return dict(k=k, familia=f, quien=f'{VARON.get(n, n)} man, {piel} skin', edad=a.choice([24, 25, 26, 27, 28, 29, 30, 32, 34, 36, 38]), ojo=a.choice(o.split('|')), rasgos=g)


if __name__ == '__main__':
    p = Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B', torch_dtype=torch.bfloat16).to('cuda'); p.set_progress_bar_config(disable=True)
    for k in range(A0, A1 + 1):
        s = f"{D}/r/{k:03d}.png"; x = saca(k); g = x['rasgos']
        if os.path.exists(s[:-4] + '.json'): continue
        t = (f"{g[0]}, {g[1]}, {g[2]}, {g[3]}. Beauty portrait, straight-on head and neck shot of one adult {x['quien']}, {x['edad']} years old, strikingly handsome male fashion model, an ordinary private person with a completely new unknown face. {g[0]}, {g[1]} with {x['ojo']} irises, {g[2]}, {g[3]}, {g[4]}, {g[5]}. "
             "Completely clean-shaven, no beard, no moustache, no stubble. Very short hair fully off the forehead, whole forehead, both temples and both ears visible. Flawless smooth even skin, no moles, no freckles, no wrinkles. Neutral relaxed closed-mouth expression with the faintest hint of a smile, eyes open looking straight into the camera, head perfectly level. "
             "Flat soft even studio light from the front, no shadows, no specular shine, plain light grey background, black crew-neck t-shirt, photorealistic, 85mm lens, sharp focus.")
        p(prompt=t, height=1536, width=1152, num_inference_steps=4, guidance_scale=1.0, generator=torch.Generator('cuda').manual_seed(90000 + k)).images[0].save(s); json.dump(x, open(s[:-4] + '.json', 'w'), ensure_ascii=False)
    print('FIN', flush=True)
