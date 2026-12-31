# RLR · Retratos inventados para la serie de hombres, uno tras otro — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
import torch, os, json, random
from diffusers import Flux2KleinPipeline
from PIL import Image
D = '/opt/prueba/serie_h'; os.makedirs(D + '/r', exist_ok=True)
p = Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B', torch_dtype=torch.bfloat16).to('cuda')
FAM = dict(
 latina=("Latin American man with warm tan skin", "dark brown|honey brown|hazel"),
 mestiza=("Mexican mestizo man with golden brown skin", "dark brown|black-brown|honey brown"),
 mediterranea=("Mediterranean man with light olive skin", "brown|hazel green|green"),
 europea=("European man with lightly tanned fair skin", "blue-grey|green|light brown"),
 nordica=("Scandinavian man with fair skin", "blue|grey|green"),
 oriental=("East Asian man with light golden skin", "dark brown|black-brown"),
 hindu=("South Asian man with medium brown skin", "dark brown|honey brown"),
 africana=("Black African man with deep brown skin", "dark brown|black-brown"),
 caribena=("Afro-Caribbean man with medium brown skin", "brown|honey brown|dark brown"),
 arabe=("Middle Eastern man with light tan skin", "dark brown|hazel|honey brown"))
ORDEN = ['latina','mediterranea','europea','oriental','caribena','nordica','mestiza','hindu','latina','arabe','africana','mediterranea']
Q = ["wide angular square jaw","defined oval jaw","strong rectangular jaw","softly squared jaw","lean tapered jaw"]; N = ["straight nose","slightly broad nose","long straight nose","nose with a subtle natural bump","short straight nose"]
L = ["full lips","medium well-shaped lips","slightly thin lips","full lower lip"]; J = ["almond eyes","deep-set eyes","wide-set friendly eyes","slightly hooded eyes","large expressive eyes"]; C = ["thick straight eyebrows","softly arched natural eyebrows","medium natural eyebrows"]
F = []
for k in range(2, 133):
    a = random.Random(f'RLR-hombre-{k}'); f = ORDEN[k % len(ORDEN)]; d, o = FAM[f]; edad = a.choice([24, 26, 28, 30, 32, 34, 36, 38, 42, 46]); ojo = a.choice(o.split('|')); g = [a.choice(x) for x in (Q, N, L, J, C)]
    t = f"Beauty portrait, straight-on head and neck shot of one adult {d}, {edad} years old, very handsome, an ordinary private person with a completely new unknown face. {g[0]}, {g[1]}, {g[2]}, {g[3]} with {ojo} irises, {g[4]}. Completely clean-shaven, no beard, no moustache, no stubble. Very short hair fully off the forehead, whole forehead and both temples visible. Slight natural asymmetry. Smooth relaxed forehead, no frown, lips closed with the faintest hint of a smile. Head perfectly level and frontal, looking into the lens, both ears visible, whole head in frame with margin. Plain dark crew neck t-shirt. Very soft even frontal light, no hard shadows, matte skin, plain light grey background. Healthy clear even skin with visible fine pores, no moles. Sharp focus, 85mm lens, real photograph."
    F.append(dict(k=k, familia=f, edad=edad, ojo=ojo)); s = f'{D}/r/{k:03d}.png'
    if not os.path.exists(s): p(prompt=t, height=1536, width=1152, num_inference_steps=4, guidance_scale=1.0, generator=torch.Generator('cuda').manual_seed(20000 + k)).images[0].save(s); print(k, flush=True)
json.dump(F, open(D + '/fichas0.json', 'w')); n = len(F)
o = Image.new('RGB', (17 * 150, -(-n // 17) * 200))
for i, f in enumerate(F): o.paste(Image.open(f"{D}/r/{f['k']:03d}.png").resize((150, 200), Image.LANCZOS), (i % 17 * 150, i // 17 * 200))
o.save(D + '/hoja.jpg', quality=88); print('HOJA', flush=True)
