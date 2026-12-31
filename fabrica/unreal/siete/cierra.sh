# RLR · cierra el explorador de archivos que se abre al importar la piel; sólo hace clic si esa ventana es la que está al frente — Ricardo López Reyero
export DISPLAY=:0 XAUTHORITY=/run/user/1001/gdm/Xauthority; w=$(xdotool search --name '^Content Browser$' | tail -1); [ -z "$w" ] && exit 0
xdotool windowactivate --sync $w; sleep .5; [ "$(xdotool getactivewindow getwindowname)" = "Content Browser" ] && xdotool mousemove 1003 38 click 1; sleep .5; xdotool mousemove 450 600
