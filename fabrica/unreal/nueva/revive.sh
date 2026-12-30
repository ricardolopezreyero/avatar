#!/bin/bash
# RLR · Si Unreal se cayó o ya no contesta, lo cierra, lo vuelve a abrir con el estudio de fotos puesto y espera a que conteste — Ricardo López Reyero
# revive.sh [vive]      con «vive» sólo pregunta si contesta. serie.sh lo usa sola cuando una mujer no sale. (Tras unas 14 horas prendido, Unreal se cae por memoria.)
P=/opt/avatar/proyecto; Q=/opt/avatar/cola; E=/tmp/revive_$$.py
vive() { echo "import unreal; print('vivo')" > $E; ue $E ${1:-20} | grep -q vivo; }
[ "$1" = vive ] && { vive; exit; }
pkill -9 -f 'UnrealEditor.*Avatar.uproject'; sleep 3; mkdir -p $Q/viejas; mv $Q/*.py $Q/*.run $Q/viejas/ 2>/dev/null
u=$(ls -t $P/Saved/Autosaves/Game/Estudio/Estudio_Auto*.umap 2>/dev/null | head -1); [ -n "$u" ] && { cp -n $P/Content/Estudio/Estudio.umap /opt/avatar/Estudio_original.umap; cp $u $P/Content/Estudio/Estudio.umap; chown avatar:avatar $P/Content/Estudio/Estudio.umap; }      # el estudio como estaba la última vez
editor; for i in $(seq 40); do sleep 5; vive 10 && break; done; vive || { echo "Unreal no abrió"; exit 1; }
cat > $E <<'P'
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Estudio/Estudio'); print('estudio', sorted(a.get_actor_label() for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()))
P
ue $E 90
