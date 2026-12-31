# RLR · obliga a Unreal a redibujar: abre las cuatro vistas y regresa a una; sólo toca si su ventana está al frente — Ricardo López Reyero
export DISPLAY=:0 XAUTHORITY=/run/user/1001/gdm/Xauthority; act() { [ "$(xdotool getactivewindow getwindowname)" = "Avatar - Unreal Editor" ]; }
act || { xdotool windowactivate --sync $(xdotool search --name "Avatar - Unreal Editor" | tail -1); sleep .3; }
act && xdotool mousemove 804 145 click 1; sleep 1.5; act && xdotool mousemove 764 145 click 1; sleep 1; xdotool mousemove 450 600
