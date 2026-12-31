# RLR · De una candidata V7, el mismo rostro más de cerca, a 1536×2048, con piel mate: más poro real para la textura — Ricardo López Reyero
"""python3 retoque7.py CARPETA ID [ID…]     de CARPETA/r2/ID.png saca CARPETA/r2/9ID a y b (dos intentos)"""
_RLR = "Ricardo López Reyero"
import torch, sys, json
from PIL import Image
from diffusers import Flux2KleinPipeline
D = sys.argv[1]; p = Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B', torch_dtype=torch.bfloat16).to('cuda'); p.set_progress_bar_config(disable=True)
T = ("Exactly the same woman with the identical face, same eyes, same nose, same lips, same bone structure, same straight-on pose, same pulled-back hair and both ears visible. Retouch: completely matte skin with no shine and no highlights on forehead, nose and cheeks, very fine realistic pores and soft natural skin texture, perfectly even skin tone, no moles, "
     "no heavy eyeshadow, only soft natural makeup, delicate separate eyelashes, detailed iris, natural lip texture. Perfectly flat even frontal light, no shadows. Tack sharp, extremely detailed, plain light grey background.")
for i in sys.argv[2:]:
    im = Image.open(f'{D}/r2/{i}.png').convert('RGB'); W, H = im.size
    im = im.crop((int(.06 * W), int(.045 * H), int(.94 * W), int(.045 * H) + int(.88 * W * 4 / 3))).resize((1536, 2048), Image.LANCZOS)
    for k, s in (('8', 11), ('9', 12)): p(prompt=T, image=im, height=2048, width=1536, num_inference_steps=4, guidance_scale=1.0, generator=torch.Generator('cuda').manual_seed(s)).images[0].save(f'{D}/r2/{k}{i}.png')
print('FIN', flush=True)
