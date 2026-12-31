# RLR · Cómo se deforma un cuerpo en cada articulación, según Unreal con sus correcciones de músculo — Ricardo López Reyero
# Dentro de Unreal, después de entera.py (que deja el cuerpo en unreal._v5). Necesita huesos83.json y ref.json (cuerpo_nuevo.sh los hace).
import unreal, os, struct, json, math
D='/opt/avatar/hombre/posturas'; os.makedirs(D,exist_ok=True); [os.remove(D+'/'+f) for f in os.listdir(D)]
A=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in A.get_all_level_actors():
    if a.get_actor_label()=='v5_cuerpo': A.destroy_actor(a)
sk=unreal._v5['Body']
a=A.spawn_actor_from_class(unreal.SkeletalMeshActor,unreal.Vector(300,3000,0)); a.set_actor_label('v5_cuerpo'); c=a.skeletal_mesh_component; c.set_skinned_asset_and_update(sk); c.set_forced_lod(1); c.set_update_animation_in_editor(True); c.set_editor_property('visibility_based_anim_tick_option',unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
RT=unreal.RelativeTransformSpace.RTS_COMPONENT; N=json.load(open('/opt/avatar/hombre/huesos83.json')); V=unreal.Vector
def dame(b): return c.get_socket_transform(b,RT)
REF=json.load(open('/opt/avatar/hombre/ref.json')); viejo={n:dame(n) for n in ('root','pelvis','hand_l')}; R={}
for n,v in REF.items(): t=unreal.Transform(); t.translation=V(*v[:3]); t.rotation=unreal.Quat(*v[3:]); R[n]=t
print(len(R),viejo,{n:R[n] for n in viejo}); P={n:t.translation for n,t in R.items()}
def u(v): l=v.length(); return V(v.x/l,v.y/l,v.z/l)
def cruz(p,q): return V(p.y*q.z-p.z*q.y,p.z*q.x-p.x*q.z,p.x*q.y-p.y*q.x)
def giro(e,g): e=u(e); s=math.sin(math.radians(g)/2); return unreal.Quat(e.x*s,e.y*s,e.z*s,math.cos(math.radians(g)/2))
def por(a,b): return unreal.Quat(a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y, a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x, a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w, a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z)
def inv(q): return unreal.Quat(-q.x,-q.y,-q.z,q.w)
def hacia(a,b): a,b=u(a),u(b); e=cruz(a,b); s=e.length(); d=a.x*b.x+a.y*b.y+a.z*b.z; return giro(e,math.degrees(math.atan2(s,d)))
LR=(('l',1),('r',-1)); POSES={}
def dos(n,f): POSES[n]=[x for l,s in LR for x in f(l,s)]
def codo(g): return lambda l,s:[('lowerarm_'+l,giro(cruz(P['lowerarm_'+l]-P['upperarm_'+l],P['hand_'+l]-P['lowerarm_'+l]),g))]
def rod(g): return lambda l,s:[('calf_'+l,giro(cruz(P['calf_'+l]-P['thigh_'+l],P['foot_'+l]-P['calf_'+l]),g))]
def apunta(h,k,v): return lambda l,s:[(h+'_'+l,hacia(P[k+'_'+l]-P[h+'_'+l],V(v[0]*s,v[1],v[2])))]
# Unreal: X izquierda de ella, Y al frente, Z arriba
dos('codo75',codo(75)); dos('codo140',codo(140)); dos('rodilla70',rod(70)); dos('rodilla135',rod(135))
for n,v in dict(brazoAbajo=(.06,0,-1),brazoT=(1,0,0),brazoArriba=(.12,0,1),brazoFrente=(.05,1,0),brazoAtras=(.3,-.8,-.7),brazoCruza=(-.6,.8,-.1),brazoArribaFrente=(.3,.75,.75)).items(): dos(n,apunta('upperarm','lowerarm',v))
for n,v in dict(piernaFrente60=(.1,.87,-.5),piernaFrente110=(.12,.94,.34),piernaAtras=(.1,-.45,-.9),piernaLado=(.75,0,-.66),piernaCruza=(-.35,.25,-.9),piernaSentadoAbierta=(.6,.8,.05)).items(): dos(n,apunta('thigh','calf',v))
def mano(g): return lambda l,s:[('hand_'+l,giro(u(P['index_metacarpal_'+l]-P['pinky_metacarpal_'+l])*s,g))]
dos('mano_a',mano(65)); dos('mano_b',mano(-60)); dos('pie_a',lambda l,s:[('foot_'+l,giro(V(1,0,0),40))]); dos('pie_b',lambda l,s:[('foot_'+l,giro(V(1,0,0),-25))]); dos('punta',lambda l,s:[('ball_'+l,giro(V(1,0,0),45))])
ESP=['spine_01','spine_02','spine_03','spine_04','spine_05']
for n,e,g in (('espalda_a',(1,0,0),15),('espalda_b',(1,0,0),-10),('espalda_lado',(0,1,0),9),('espalda_giro',(0,0,1),12)): POSES[n]=[(b,giro(V(*e),g)) for b in ESP]
POSES['reposo']=[]; n0=list(POSES)
pad={}; 
for n in R: p=str(c.get_parent_bone(n)); pad[n]=p
at=unreal.AssetToolsHelpers.get_asset_tools(); import time; NOM='H1P%d'%time.time_ns()
f=unreal.AnimSequenceFactory(); f.set_editor_property('target_skeleton',sk.skeleton); f.set_editor_property('preview_skeletal_mesh',sk); s=at.create_asset(NOM,'/Game/ArmadaHombre',unreal.AnimSequence,f); k=s.controller; k.open_bracket(unreal.Text('v5'),False); k.set_frame_rate(unreal.FrameRate(30,1),False); K=6; k.set_number_of_frames(unreal.FrameNumber(len(n0)*K),False)
mov={}
for q,n in enumerate(n0):
    for b,g in POSES[n]: mov.setdefault(b,{})[q]=g
T=len(n0)*K+1
for b in [n for n in R if pad[n] in R or n=='root']:
    p=R.get(pad[b]); l=R[b]; lq=por(inv(p.rotation),l.rotation) if p else l.rotation; lp=p.rotation.inversed().rotate_vector(l.translation-p.translation) if p else l.translation; Q=[]
    for t in range(T):
        g=mov.get(b,{}).get(min(t//K,len(n0)-1)); Q.append(por(inv(p.rotation),por(g,l.rotation)) if g and p else lq)
    k.add_bone_curve(b,False); k.set_bone_track_keys(b,[lp]*T,Q,[V(1,1,1)]*T,False)
k.close_bracket(False)
try: s.set_editor_property('retarget_source_asset',sk); print('fuente',s.get_editor_property('retarget_source_asset'))
except Exception as x: print(repr(x))
c.override_animation_data(s,False,False,0.,0.)
G=unreal.GeometryScript_SceneUtils; Qm=unreal.GeometryScript_MeshQueries; Ls=unreal.GeometryScript_List; op=unreal.GeometryScriptCopyMeshFromComponentOptions(); E=dict(i=0,k=-40,e=0)
print('cuerpo',[str(x) for x in (s.get_play_length(),)],n0)
LS=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
def paso(dt):
    try:
        LS.editor_invalidate_viewports()
        i=E['i']; 
        c.set_position((i*K+K/2)/30.,False)
        E['k']+=1
        if E['k']<6: return
        m=unreal.DynamicMesh(); G.copy_mesh_from_component(c,m,op,False); v=Qm.get_all_vertex_positions(m,False); v=next(q for q in v if isinstance(q,unreal.GeometryScriptVectorList)); X=Ls.convert_vector_list_to_array(v)
        open(f'{D}/{n0[i]}.bin','wb').write(b''.join(struct.pack('<3f',p.x,p.y,p.z) for p in X)); W={b:[round(q,5) for q in (lambda t:(*t.translation.to_tuple(),*t.rotation.to_tuple()))(dame(b))] for b in R}; open(D+'/huesos.jsonl','a').write(json.dumps(dict(n=n0[i],v=len(X),h=W))+'\n'); E['i']+=1; E['k']=0
    except Exception as x: open(D+'/error.txt','a').write(repr(x)+'\n'); E['e']+=1; E['k']=0
    if E['i']>=len(n0) or E['e']>2: unreal.unregister_slate_post_tick_callback(H); open(D+'/listo','w').write('ok')
H=unreal.register_slate_post_tick_callback(paso)
