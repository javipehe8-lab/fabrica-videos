#!/usr/bin/env bash
# Genera un episodio completo. Uso: bash hacer_episodio.sh N [en]
# Español: stick/guionN.py -> videos/El_Sonriente_ParteN.mp4
# 3AM:     bash hacer_episodio.sh 3am1 -> videos/3am/Si_Oyes_Esto_1.mp4
# Bloques: bash hacer_episodio.sh bloque1 -> videos/bloques/Bloques_1.mp4
# ¿Cuál es el de verdad? (23:00 desde el 28/12/2026): bash hacer_episodio.sh dobleK -> videos/doble/Cual_Es_El_De_Verdad_K.mp4
# Inglés:  stick/guionN_en.py (mismas escenas, texto traducido) -> videos/en/The_Grinner_PartN.mp4
set -e
N="$1"; L="${2:-es}"; ROOT="$(cd "$(dirname "$0")" && pwd)"; cd "$ROOT/stick"
export EP="$N"
if [ "$L" = "en" ]; then
  export IDIOMA=en; SUF="_en"; OUTDIR="$ROOT/videos/en"; OUT="$OUTDIR/The_Grinner_Part$N.mp4"
else
  unset IDIOMA; SUF=""; OUTDIR="$ROOT/videos"; OUT="$OUTDIR/El_Sonriente_Parte$N.mp4"
fi
# Serie "Si oyes esto a las 3AM": N = 3amK (guion3amK.py / escenas3amK.py) -> videos/3am/Si_Oyes_Esto_K.mp4
case "$N" in 3am*) K="${N#3am}"
  if [ "$L" = "en" ]; then OUTDIR="$ROOT/videos/3am/en"; OUT="$OUTDIR/If_You_Hear_This_$K.mp4"
  else OUTDIR="$ROOT/videos/3am"; OUT="$OUTDIR/Si_Oyes_Esto_$K.mp4"; fi;;
  reglas*) K="${N#reglas}"
  if [ "$L" = "en" ]; then OUTDIR="$ROOT/videos/reglas/en"; OUT="$OUTDIR/Rules_$K.mp4"
  else OUTDIR="$ROOT/videos/reglas"; OUT="$OUTDIR/Reglas_$K.mp4"; fi;;
  noche*) K="${N#noche}"
  if [ "$L" = "en" ]; then OUTDIR="$ROOT/videos/turno/en"; OUT="$OUTDIR/Night_Shift_$K.mp4"
  else OUTDIR="$ROOT/videos/turno"; OUT="$OUTDIR/Turno_de_Noche_$K.mp4"; fi;;
  leyenda*) K="${N#leyenda}"; OUTDIR="$ROOT/videos/leyendas"; OUT="$OUTDIR/Leyenda_$K.mp4";;
  doble*) K="${N#doble}"; OUTDIR="$ROOT/videos/doble"; OUT="$OUTDIR/Cual_Es_El_De_Verdad_$K.mp4";;
  hilo*) K="${N#hilo}"; OUTDIR="$ROOT/videos/hilos"; OUT="$OUTDIR/Hilos_Malditos_$K.mp4";;
  pueblo*) K="${N#pueblo}"; OUTDIR="$ROOT/videos/pueblo"; OUT="$OUTDIR/En_Este_Pueblo_$K.mp4";;
  bloque*) K="${N#bloque}"; OUTDIR="$ROOT/videos/bloques"; OUT="$OUTDIR/Bloques_$K.mp4";;
  cur*) K="${N#cur}"; OUTDIR="$ROOT/videos/curiosidades"; OUT="$OUTDIR/Curiosidad_$K.mp4";; esac
python3.13 voz.py "voz$N$SUF"
python3.13 render.py "voz$N$SUF" "out$N$SUF" --preview   # out$N$SUF/preview.png: REVISAR antes de publicar
python3.13 render.py "voz$N$SUF" "out$N$SUF"
python3.13 sonido.py "voz$N$SUF" "out$N$SUF"
mkdir -p "$OUTDIR"
ffmpeg -y -v error -i "out$N$SUF/video_mudo.mp4" -i "out$N$SUF/audio.wav" -map 0:v -map 1:a \
  -c:v libx264 -preset veryfast -crf 23 -maxrate 6M -bufsize 12M -pix_fmt yuv420p \
  -af "loudnorm=I=-14:TP=-1.2:LRA=9" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
ls -la "$OUT"
