# RLR · Las candidatas para la mujer V7: retratos inventados, para escoger a la más guapa — Ricardo López Reyero
"""python3 retratos7.py CARPETA DESDE HASTA     deja CARPETA/r2/NNN.png y .json. Ninguna es una persona real; todas adultas."""
_RLR = "Ricardo López Reyero"
import torch, os, json, random, sys
from diffusers import Flux2KleinPipeline
D, A0, A1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(D + '/r2', exist_ok=True)
QUIEN = [("Mexican and Spanish mixed woman, light golden skin", "hazel green"), ("Brazilian and Italian mixed woman, warm honey skin", "light green"), ("Lebanese and French mixed woman, light olive skin", "hazel"), ("Colombian woman, warm golden skin", "honey brown"),
         ("Argentinian woman, light warm skin", "grey-green"), ("Persian and Ukrainian mixed woman, light neutral skin", "blue-green"), ("Mexican norteña woman, light tan skin", "amber hazel"), ("Venezuelan and Portuguese mixed woman, golden skin", "green")]
CARA = ["slender delicate oval face with a small softly pointed chin", "refined heart-shaped face with a small chin and slim jaw", "sculpted narrow face with high cheekbones, slightly hollow cheeks and a slim tapered jaw", "petite harmonious V-line face, short lower face"]
OJOS = ["very large almond eyes, gently upturned cat-eye shape", "big luminous wide-set almond eyes", "large softly hooded siren eyes, upturned outer corners"]; NARIZ = ["small narrow straight nose with a refined tip", "petite slender nose with a subtly upturned tip"]
BOCA = ["full plump lips with a crisp cupid's bow, mouth not wide", "voluminous heart-shaped lips, small mouth width", "full softly parted-looking closed lips, fuller lower lip"]; CEJA = ["full feathered brushed-up eyebrows, softly arched", "straight full natural eyebrows, slightly lifted tails"]
p = Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B', torch_dtype=torch.bfloat16).to('cuda'); p.set_progress_bar_config(disable=True)
for k in range(A0, A1 + 1):
    a = random.Random(f'RLR-V7-{k}'); q, ojo = QUIEN[k % len(QUIEN)]; x = dict(k=k, quien=q, edad=a.choice([26, 27, 28, 29, 30]), ojo=ojo, rasgos=[a.choice(v) for v in (CARA, OJOS, NARIZ, BOCA, CEJA)]); g = x['rasgos']; s = f'{D}/r2/{k:03d}.png'
    if os.path.exists(s): continue
    t = (f"{g[0]}, {g[1]}, {g[2]}, {g[3]}. High-end luxury cosmetics campaign close-up, straight-on head and neck shot of one adult {q}, {x['edad']} years old, breathtakingly gorgeous top supermodel, extraordinary rare beauty, completely new unknown face. {g[0]}, {g[1]} with striking {ojo} irises, {g[2]}, {g[3]}, {g[4]}, long graceful neck, small ears flat against the head. "
         "All hair pulled back tightly in a low bun, whole forehead, both temples and both ears visible, no loose hair on the face. Flawless even glowing skin with very fine pores, no moles, no freckles, no blemishes, no wrinkles, soft natural makeup, thin dark lash line, soft rosy nude satin lips. Neutral serene closed-mouth expression, eyes open looking straight into the camera, head perfectly level. "
         "Flat soft even studio light from the front, no shadows, no specular shine, plain light grey background, black crew-neck t-shirt, photorealistic, 100mm lens, sharp focus.")
    p(prompt=t, height=1536, width=1152, num_inference_steps=4, guidance_scale=1.0, generator=torch.Generator('cuda').manual_seed(71000 + k)).images[0].save(s); json.dump(x, open(s[:-4] + '.json', 'w'), ensure_ascii=False)
print('FIN', flush=True)
