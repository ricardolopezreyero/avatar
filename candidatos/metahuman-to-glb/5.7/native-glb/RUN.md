# RUN.md — 5.7 native-glb pipeline runner

Runs the five deterministic stages that export a UE 5.7 MetaHuman to a web-ready GLB with 51 ARKit blendshapes and a Three.js viewer.

## Setup

Copy `_config/pipeline.example.yaml` to `_config/pipeline.yaml` and set:
- `ue_editor_cmd`: path to `UnrealEditor-Cmd.exe` (UE 5.7)
- `ue_project`: path to your `.uproject`
- `blender_exe`: path to `blender.exe` (Blender 5.x)

## Step 1 — Bootstrap the character folder

```powershell
python 5.7/native-glb/tools/bootstrap_character.py --asset /Game/<Name>/MHC_<Name>
```

This creates `characters/<id>/manifest.json` with all stages initialized to `pending`.

## Step 2 — Run stages 00 → 04 in order

```powershell
./5.7/native-glb/stages/00-unreal-assemble/tools/run_assemble.ps1 -Char <id>
./5.7/native-glb/stages/01-unreal-glb-export/tools/run_export.ps1   -Char <id>
./5.7/native-glb/stages/02-blender-assemble/tools/run_assemble.ps1  -Char <id>
./5.7/native-glb/stages/03-export-to-glb/tools/run_export.ps1       -Char <id>
./5.7/native-glb/stages/04-webview-build/tools/run_site.ps1         -Char <id>
```

## Stages

| NN | Stage | Manifest key | Typical time |
|---|---|---|---|
| 00 | `unreal-assemble` | `00_unreal_assemble` | ~1-2 min |
| 01 | `unreal-glb-export` | `01_unreal_glb_export` | ~1-2 min |
| 02 | `blender-assemble` | `02_blender_assemble` | ~60-90 s |
| 03 | `export-to-glb` | `03_glb_export` | ~30-60 s |
| 04 | `webview-build` | `04_webview_build` | ~5 s |

Output GLB: `5.7/native-glb/docs/characters/<id>/<id>.glb`.
