# RLR · Paso de la V4 en Unreal — Ricardo López Reyero
import sys, importlib, json, unreal
sys.path.insert(0, '/opt/avatar/circuito/o')
import taller, recetas; importlib.reload(taller); importlib.reload(recetas); M = taller.M
c = taller.crea('Cuatro', recetas.CUATRO)
for n in '%D%'.split(','):
    d = json.load(open('/opt/avatar/circuito/o/%s.json' % n))
    for _ in range(6): M.translate_face_landmarks(c, list(range(81)), [unreal.Vector(*[v / 6 for v in x]) for x in d])
M.commit_face_state(c); M.assemble_for_preview(c); taller.tine(c, recetas.CUATRO); taller.EAL.save_loaded_asset(c); print(c.get_name())
taller.luces(principal=9, relleno=12, contra=6, contra2=5, ancho=dict(principal=(240, 240), relleno=(260, 260))); taller.camara(dist=200)
