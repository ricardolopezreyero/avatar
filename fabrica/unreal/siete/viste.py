# RLR · V7.1 en Unreal, paso 5: le pone piel, pelo, cejas, ojos, maquillaje y ropa según viste.json — Ricardo López Reyero
# RLR · V7.1 en Unreal, paso 5: piel, ojos, maquillaje, cejas, pelo, ropa y luz — Ricardo López Reyero
import unreal, sys, json, time, os
sys.path.insert(0,'/opt/avatar/serie/fabrica/unreal/nueva'); import taller, molde
from taller import pon, col
M, A, EAL = taller.M, taller.A, taller.EAL; X=json.load(open('/tmp/viste.json')); LC=unreal.LinearColor
molde.limpia(); P='/Game/Avatares/Siete_'+time.strftime('%d%H%M%S'); c=EAL.duplicate_asset(open('/tmp/siete_forma').read(),P); K=c.internal_collection; G=taller.OPC+'Grooms/Bindings/'
for h,w in (('Hair','Hair/WI_Hair_'+X['pelo']),('Eyebrows','Eyebrows/WI_Eyebrows_'+X['cejas']),('Eyelashes','Eyelashes/WI_Eyelashes_'+X.get('pestanas','L_Curl'))): K.default_instance.set_single_slot_selection(slot_name=h,item_key=K.try_add_item_from_wardrobe_item(h,unreal.load_asset(G+w)))
if X.get('importa'):
    t=unreal.AssetImportTask(); pon(t,dict(filename='/tmp/T_Siete_Piel.png',destination_path='/Game/Siete',replace_existing=True,automated=True,save=True)); unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
piel=unreal.load_asset('/Game/Siete/T_Siete_Piel')
M.try_add_object_to_edit(c); s=c.skin_settings; p=s.skin; pon(p,dict(u=X['tono'],v=X['matiz'],roughness=X['brillo'])); s.skin=p
o=s.texture_overrides; m=o.get_editor_property('face'); m[unreal.FaceTextureType.BASECOLOR]=piel; o.set_editor_property('face',m); s.set_editor_property('texture_overrides',o); s.set_editor_property('enable_texture_overrides',True); M.commit_skin_settings(c,s)
e=c.eyes_settings
for l in ('eye_left','eye_right'):
    q=e.get_editor_property(l); w=q.get_editor_property('iris'); pon(w,dict(primary_color_u=X['iris'][0],primary_color_v=X['iris'][1],global_saturation=X['iris'][2],global_tint=col(*X['iris_luz']))); q.set_editor_property('iris',w); w=q.get_editor_property('pupil'); pon(w,dict(dilation=X.get('pupila',1.0))); q.set_editor_property('pupil',w); e.set_editor_property(l,q)
M.commit_eyes_settings(c,e); q=c.makeup_settings
for z,v in dict(eyes=dict(opacity=X['linea']),blush=dict(intensity=X['rubor']),lips=dict(opacity=X['labial'],roughness=.33,color=col(*X['labio'])),foundation=dict(apply_foundation=False)).items(): w=q.get_editor_property(z); pon(w,v); q.set_editor_property(z,w)
M.commit_makeup_settings(c,q); a=M.spawn_meta_human_actor(c); a.set_actor_label('est_persona'); M.assemble_for_preview(c)
R=dict(pelo=dict(Melanin=X['mel'],Redness=X['roj'],Roughness=X.get('rug',.35),bUseOmbre=True,OmbreShift=X['om'][0],OmbreContrast=X['om'][1],OmbreIntensity=X['om'][2]),cejas=dict(Melanin=X['cmel'],Redness=.3),pestanas=dict(Melanin=1.),ropa=dict(PrimaryColorShirt=col(.014,.014,.016),PrimaryColorShort=col(.014,.014,.016))); taller.tine(c,R)
for g in a.get_components_by_class(unreal.GroomComponent):
    g.set_enable_simulation(False); n=g.get_name()
    for mt in g.get_materials():
        if not isinstance(mt,unreal.MaterialInstanceDynamic): continue
        if n=='Hair':
            for k,v in dict(Ombre=1.,OmbreShift=X['om'][0],OmbreContrast=X['om'][1],OmbreIntensity=X['om'][2],OmbreMelanin=X['om'][3],OmbreRedness=X['om'][4]).items(): mt.set_scalar_parameter_value(k,v)
        if n=='Eyebrows': mt.set_vector_parameter_value('hairDye',LC(*X['ctinte'],1))
    w={'Eyebrows':(X['cancho'],.35),'Hair':(X.get('hancho',.007),.4)}.get(n)
    if w:
        z=g.get_editor_property('groom_asset'); L=list(z.get_editor_property('hair_groups_rendering'))
        for r in L: y=r.get_editor_property('geometry_settings'); y.set_editor_property('hair_width',w[0]); y.set_editor_property('hair_width_override',True); y.set_editor_property('hair_tip_scale',w[1]); r.set_editor_property('geometry_settings',y)
        z.set_editor_property('hair_groups_rendering',L)
f=next(k for k in a.get_components_by_class(unreal.SkeletalMeshComponent) if k.get_name()=='Face')
for i in (0,9,11): f.get_material(i).set_texture_parameter_value('Basecolor',piel)
for k in a.get_components_by_class(unreal.MeshComponent):
    if 'Cloth' in k.get_name():
        for i,mt in enumerate(k.get_materials()):
            if not isinstance(mt,unreal.MaterialInstanceDynamic): mt=k.create_dynamic_material_instance(i,mt)
            N=[str(n) for n in unreal.MaterialEditingLibrary.get_vector_parameter_names(mt.get_base_material())]; pass
            for n in N:
                if 'color' in n.lower() or 'tint' in n.lower(): mt.set_vector_parameter_value(n,LC(.014,.014,.016,1))
EAL.save_loaded_asset(c); open('/tmp/siete_nombre','w').write(P); print('lista',P)
