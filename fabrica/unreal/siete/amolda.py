# RLR · V7.1 en Unreal, paso 3: su cara se acomoda a la forma de la 7.1 y se mide cuánto falta — Ricardo López Reyero
import unreal, array, sys, json
sys.path.insert(0,'/opt/avatar/serie/fabrica/unreal/nueva'); import taller, molde
M, EAL = taller.M, taller.EAL; P=open('/tmp/siete_nombre').read(); c=unreal.load_asset(P); M.is_object_added_for_editing(c) or M.try_add_object_to_edit(c)
t=array.array('f'); t.frombytes(open('/tmp/meta.f32','rb').read()); V=lambda a,b:[unreal.Vector(t[3*i],t[3*i+1],t[3*i+2]) for i in range(a,b)]
def mide(q):
    f=next(k for k in molde.actor('est_persona').get_components_by_class(unreal.SkeletalMeshComponent) if k.get_name()=='Face'); r=M.get_mesh_data_for_conforming(f.get_skeletal_mesh_asset())[0]
    e=sorted(((r[i].x-t[3*i])**2+(r[i].y-t[3*i+1])**2+(r[i].z-t[3*i+2])**2)**.5*10 for i in range(0,24049,3) if r[i].y>2 and r[i].z>149); print(q,'mm mediana %.2f p90 %.2f max %.2f'%(e[len(e)//2],e[int(len(e)*.9)],e[-1])); return r
mide('antes')
o=unreal.FitToTargetOptions(); o.set_editor_property('alignment_options',unreal.MetaHumanAlignmentOptions.NONE); o.set_editor_property('disable_high_frequency_delta',False); o.set_editor_property('adapt_neck',True)
p=unreal.MetaHumanCharacterFitToVerticesParams(); p.set_editor_property('options',o); p.set_editor_property('head_vertices',V(0,24049)); p.set_editor_property('left_eye_vertices',V(28955,29725)); p.set_editor_property('right_eye_vertices',V(29725,30495)); p.set_editor_property('teeth_vertices',V(24049,28295))
print('amolda',M.fit_state_to_target_vertices(c,p)); M.commit_face_state(c); r=mide('después'); array.array('f',[x for v in r for x in v.to_tuple()]).tofile(open('/tmp/queda.f32','wb'))
M.assemble_for_preview(c); EAL.save_loaded_asset(c)
G='/MetaHumanCharacter/Optional/Grooms/Bindings/'
print([p.split('.')[-1][8:] for p in EAL.list_assets(G+'Hair')]); print([p.split('.')[-1][12:] for p in EAL.list_assets(G+'Eyebrows')])
print(c.skin_settings.texture_overrides.face.export_text() if hasattr(c.skin_settings.texture_overrides,'face') else dir(c.skin_settings.texture_overrides)); print([x for x in dir(unreal) if 'FaceTextureType' in x])
