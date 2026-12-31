# RLR · Retratos inventados para la serie de mujeres M2 a M301 — Ricardo López Reyero
"""python3 retratos.py CARPETA DESDE HASTA     deja CARPETA/r/NNN.png y CARPETA/r/NNN.json. Ninguna es una persona real.
Para que no parezcan hermanas, cada retrato sortea por separado su familia, la forma de la cara, los ojos, la nariz, la boca, los pómulos y las cejas; ningún renglón se repite."""
_RLR = "Ricardo López Reyero"
import torch, os, json, random, sys
from diffusers import Flux2KleinPipeline
D, A0, A1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(D + '/r', exist_ok=True)
FAM = dict(
 latina=("Latin American woman, warm tan skin", "dark brown|honey brown|hazel|green"), mestiza=("Mexican mestiza woman, golden brown skin", "dark brown|honey brown|amber"),
 mediterranea=("Mediterranean woman, light olive skin", "brown|hazel|green"), europea=("Central European woman, fair neutral skin", "blue-grey|green|light brown"),
 nordica=("Scandinavian woman, very fair rosy skin", "ice blue|grey|blue-green"), eslava=("Slavic woman, fair cool skin", "grey-blue|green|pale blue"),
 celta=("Irish woman, pale skin", "green|blue|hazel"), oriental=("East Asian woman, light porcelain golden skin", "dark brown|black-brown"),
 sureste=("Southeast Asian woman, light bronze skin", "dark brown|warm brown"), hindu=("South Asian woman, medium brown skin", "dark brown|honey brown|hazel"),
 africana=("East African woman, deep brown skin", "dark brown|black-brown"), oeste=("West African woman, rich dark skin", "dark brown|black-brown"),
 caribena=("Afro-Caribbean mixed woman, caramel skin", "brown|honey brown|green"), arabe=("Levantine Middle Eastern woman, light tan skin", "dark brown|hazel|honey brown"),
 persa=("Persian woman, light olive skin", "dark brown|green|amber"), brasilena=("Brazilian woman, sun-kissed bronze skin", "honey brown|green|dark brown"))
ORDEN = 'latina europea africana oriental mediterranea caribena nordica persa mestiza eslava hindu brasilena celta oeste sureste arabe latina mediterranea brasilena eslava'.split()
FORMA = ["perfect oval face","heart-shaped face with a delicate pointed chin","diamond face with striking wide cheekbones","softly square face with an elegant defined jaw","long elegant aristocratic face","short round youthful-adult face with soft cheeks","triangular tapered face, narrow chin","rectangular model face with strong bone structure"]
OJOS = ["large round doe eyes","upturned cat-like eyes","long almond eyes","slightly downturned romantic eyes","wide-set eyes","deep-set intense eyes","soft hooded eyes","close-set piercing eyes"]
NARIZ = ["small slightly upturned button nose","straight slender nose","refined nose with a subtle high bridge","short straight nose with a rounded tip","softly wide elegant nose","long narrow noble nose"]
BOCA = ["very full pouty lips","wide generous mouth","small heart-shaped lips with a marked cupid's bow","medium natural lips","fuller lower lip","long softly curved lips"]
POM = ["high sculpted cheekbones","soft subtle cheekbones","very prominent angular cheekbones","round apple cheeks"]; CEJA = ["straight natural eyebrows","high arched eyebrows","thick natural eyebrows","thin softly arched eyebrows","long low eyebrows"]
# Del 501 en adelante: por país y no por familia (con pocas familias salían hermanas). país, piel, ojos que le van, familia
PAIS = [x.split('/') for x in """Swedish/very fair rosy/ice blue|grey|blue/nordica;Norwegian/fair/blue|blue-green/nordica;Icelandic/porcelain/pale blue|green/nordica;Finnish/very fair/ice blue|grey/nordica;Irish/pale/green|blue|hazel/celta;Scottish/pale rosy/green|blue-grey/celta;English/fair/blue|hazel|green/europea
French/light neutral/hazel|brown|green/europea;Italian/light olive/brown|green|hazel/mediterranea;Spanish/light olive/dark brown|hazel/mediterranea;Portuguese/olive/brown|green/mediterranea;Greek/olive/brown|hazel/mediterranea;Croatian/light tan/green|blue-grey/eslava;Serbian/light olive/brown|green/eslava;Polish/fair/blue-grey|green/eslava
Russian/fair cool/grey-blue|green/eslava;Ukrainian/fair/blue|hazel/eslava;Czech/fair/blue|green/eslava;Hungarian/light/hazel|green/europea;Romanian/light olive/brown|green/europea;Georgian/light olive/dark brown|hazel/persa;Armenian/olive/dark brown|amber/persa;Turkish/light tan/green|brown/arabe;Lebanese/light tan/hazel|dark brown/arabe
Egyptian/tan/dark brown|honey brown/arabe;Moroccan/tan/honey brown|dark brown/arabe;Tunisian/light brown/brown|green/arabe;Iranian/light olive/dark brown|green/persa;Afghan/light tan/green|hazel/persa;Pakistani/light brown/hazel|dark brown/hindu;Punjabi Indian/light brown/honey brown|dark brown/hindu;Tamil Indian/deep brown/dark brown/hindu;Bengali/medium brown/dark brown/hindu;Sri Lankan/brown/dark brown/hindu;Nepali/light brown/dark brown/sureste
Kazakh/light golden/brown|hazel/oriental;Mongolian/light rosy golden/dark brown/oriental;Korean/light porcelain/dark brown/oriental;Japanese/fair/dark brown/oriental;Northern Chinese/light/dark brown/oriental;Cantonese/light golden/black-brown/oriental;Vietnamese/light golden/dark brown/sureste;Thai/light bronze/dark brown/sureste;Filipina/golden tan/warm brown/sureste;Indonesian/bronze/dark brown/sureste
Polynesian/bronze/dark brown/sureste;Ethiopian/medium deep brown/dark brown/africana;Somali/deep brown/dark brown/africana;Sudanese/very dark ebony/black-brown/africana;Kenyan/dark brown/dark brown/africana;Nigerian/rich dark/dark brown/oeste;Ghanaian/dark/black-brown/oeste;Senegalese/very dark/black-brown/oeste;South African mixed/caramel/hazel|brown/caribena;Jamaican/brown/brown|honey brown/caribena;Dominican/caramel/honey brown|green/caribena;Cuban/tan/hazel|brown/latina
Colombian/warm tan/honey brown|green/latina;Venezuelan/light tan/hazel|green/latina;Brazilian/bronze/green|honey brown/brasilena;Argentinian/light/green|blue/latina;Peruvian/golden brown/dark brown/mestiza;Mexican/golden brown/dark brown|honey brown/mestiza;Mexican norteña/light tan/hazel|green/mestiza;Chilean/light/brown|green/latina;Puerto Rican/caramel/green|brown/caribena;Ethiopian-Italian mixed/light brown/green|amber/caribena;Japanese-Brazilian mixed/light golden/hazel|brown/oriental;Indian-English mixed/light brown/green|hazel/hindu;Korean-Swedish mixed/fair/grey|green/oriental""".replace('\n', ';').split(';')]
FORMA2 = ["very slim oval face","sharp heart-shaped face with a tiny pointed chin","sculpted diamond face with razor cheekbones","long slender aristocratic face","petite short face with a delicate small jaw","slim angular face with a crisp narrow jaw","soft round baby-faced adult face with dimples","narrow V-shaped face"]
OJOS2 = ["huge round doe eyes","strongly upturned feline eyes","long narrow almond eyes","big slightly droopy sensual eyes","very wide-set eyes","deep-set eyes under low brows","hooded siren eyes","large sparkling almond eyes"]
NARIZ2 = ["tiny upturned button nose","thin straight Grecian nose","elegant nose with a soft high bridge","short rounded nose","softly wide beautiful nose","long narrow refined nose","small concave ski-slope nose"]
BOCA2 = ["very plump pouty lips","wide full mouth","tiny heart-shaped lips with a sharp cupid's bow","thin elegant lips","heavy lower lip","long gently smiling lips"]


def saca(k):
    global usadas
    a = random.Random(f'RLR-mujer-{k}')
    if k > 500:
        n, piel, o, f = PAIS[(k * 37) % len(PAIS)]; g = tuple(x[(k * p + k // len(x)) % len(x)] for x, p in ((FORMA2, 3), (OJOS2, 5), (NARIZ2, 3), (BOCA2, 5))) + (a.choice(POM), a.choice(CEJA)); quien = f'{n} woman, {piel} skin'
    else:
        f = ORDEN[k % len(ORDEN)]; quien, o = FAM[f]
        while True:
            g = tuple(a.choice(x) for x in (FORMA, OJOS, NARIZ, BOCA, POM, CEJA))
            if (f, g[0], g[1]) not in usadas and (g[1], g[2], g[3], g[4]) not in usadas: break
        usadas |= {(f, g[0], g[1]), (g[1], g[2], g[3], g[4])}
    return dict(k=k, familia=f, quien=quien, edad=a.choice([23, 24, 25, 26, 27, 28, 29, 30, 32, 34, 36]), ojo=a.choice(o.split('|')), rasgos=g)


usadas = set(); F = [saca(k) for k in range(1 if A1 <= 500 else A0, A1 + 1)]; F = [x for x in F if x['k'] >= A0]
if __name__ == '__main__':
    p = Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B', torch_dtype=torch.bfloat16).to('cuda'); p.set_progress_bar_config(disable=True)
    for x in F:
        s = f"{D}/r/{x['k']:03d}.png"; g = x['rasgos']
        if os.path.exists(s): continue
        t = (f"{g[0]}, {g[1]}, {g[2]}, {g[3]}. " if x['k'] > 500 else '') + (f"Beauty portrait, straight-on head and neck shot of one adult {x['quien']}, {x['edad']} years old, breathtakingly beautiful fashion model, an ordinary private person with a completely new unknown face. {g[0]}, {g[1]} with {x['ojo']} irises, {g[2]}, {g[3]}, {g[4]}, {g[5]}. "
             "All hair pulled back tightly in a low bun, whole forehead, both temples and both ears visible, no loose hair on the face. Flawless smooth even skin, clean, no moles, no freckles, minimal natural makeup, thin dark eyelash line. Neutral relaxed closed-mouth expression, eyes open looking straight into the camera, head perfectly level. "
             "Flat soft even studio light from the front, no shadows, no specular shine, plain light grey background, black crew-neck t-shirt, photorealistic, 85mm lens, sharp focus.")
        p(prompt=t, height=1536, width=1152, num_inference_steps=4, guidance_scale=1.0, generator=torch.Generator('cuda').manual_seed(50000 + x['k'])).images[0].save(s); json.dump(x, open(s[:-4] + '.json', 'w'), ensure_ascii=False)
    print('FIN', flush=True)
