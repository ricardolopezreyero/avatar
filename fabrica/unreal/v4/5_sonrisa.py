# RLR · Paso de la V4 en Unreal — Ricardo López Reyero
import sys, unreal
sys.path.insert(0, '/opt/avatar/orden6')
import taller; M = taller.M; c = unreal.load_asset('/Game/Avatares/Cuatro_003'); print('edita', M.is_object_added_for_editing(c))
V = unreal.Vector; M.translate_face_landmarks(c, [48, 32, 11, 17], [V(-.10, -.06, .24), V(.10, -.06, .24), V(-.03, .06, .08), V(.03, .06, .08)]); M.commit_face_state(c); taller.EAL.save_loaded_asset(c)
