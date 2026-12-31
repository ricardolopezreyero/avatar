# RLR · V7.1 en Unreal, paso 6: luz de belleza y encuadre — Ricardo López Reyero
import unreal, sys, json
sys.path.insert(0,'/opt/avatar/serie/fabrica/unreal/nueva'); import taller, molde
X=json.load(open('/tmp/viste.json')); L=X['luz']; f=molde.actor('est_fondo').get_component_by_class(unreal.StaticMeshComponent); b=f.get_material(0); print('fondo',b.get_path_name() if b else None)
m=f.create_dynamic_material_instance(0,unreal.load_asset('/Engine/BasicShapes/BasicShapeMaterial')); m.set_vector_parameter_value('Color',unreal.LinearColor(*X['fondo'],1))
molde.actor('est_cielo').get_component_by_class(unreal.SkyLightComponent).set_editor_property('intensity',L['cielo'])
taller.luces(principal=L['p'],relleno=L['r'],contra=L['c'],contra2=L['c2'],ancho=dict(principal=(L['w'],L['w']),relleno=(300,300),contra=(160,200),contra2=(160,200))); taller.camara(dist=X['dist'],alto=X['alto'],focal=X.get('focal',85),apert=X.get('ap',8.))
