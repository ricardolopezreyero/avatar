# RLR · que Unreal siga dibujando aunque la ventana no esté al frente — Ricardo López Reyero
import unreal
c=unreal.load_object(None,'/Script/UnrealEd.Default__EditorPerformanceSettings')
for k in ('bThrottleCPUWhenNotForeground','bMonitorEditorPerformance'):
    try: print(k,c.get_editor_property(k)); c.set_editor_property(k,False); print(k,c.get_editor_property(k))
    except Exception as e: print(k,str(e)[:200])
for v in ('Slate.bAllowThrottling','t.IdleWhenNotForeground','Slate.EnableGlobalInvalidation'): print(v,unreal.SystemLibrary.get_console_variable_string_value(v))
