#!/bin/zsh
# Druckdatei CMYK aus dem Flyer-PDF (30.11.2026). Liegt in entwicklung/, geht nie auf main.
#   1. CMYK mit Profil Coated FOGRA39 (aus Adobe Illustrator), Texte als Vektorpfade (keine Schriftprobleme beim Drucker)
#   2. Schwarz und Grau nur auf der K-Platte (schwarz_auf_k.py) – kleine Schrift franst sonst bei Passerversatz aus
# Aufruf:  entwicklung/werkzeuge/flyer_druck.sh 6.2 6.2.2      Ergebnis: assets/projekte/avrg/flyer/flyer-din-lang-entwurf-<nr>-druck-cmyk.pdf
set -e
HIER=${0:A:h}; FLYER=${HIER:h:h}/assets/projekte/avrg/flyer
TMP=$(mktemp -d); trap 'rm -rf -- "${TMP:?}"' EXIT
cp "/Library/Application Support/Adobe/Color/Profiles/Recommended/CoatedFOGRA39.icc" $TMP/fogra39.icc
for NR in $@; do
  N=${NR//./-}
  gs -q -dSAFER --permit-file-read=$TMP/ -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -dCompatibilityLevel=1.6 -dPDFSETTINGS=/prepress \
     -dAutoRotatePages=/None -sColorConversionStrategy=CMYK -sProcessColorModel=DeviceCMYK -sOutputICCProfile=$TMP/fogra39.icc \
     -dOverrideICC -dNoOutputFonts -sOutputFile=$TMP/a.pdf $FLYER/flyer-din-lang-entwurf-$N.pdf
  gs -q -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -dCompressPages=false -dCompressStreams=false -dAutoRotatePages=/None -sOutputFile=$TMP/b.pdf $TMP/a.pdf
  python3 $HIER/schwarz_auf_k.py $TMP/b.pdf $TMP/c.pdf > /dev/null
  gs -q -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -dCompatibilityLevel=1.6 -dAutoRotatePages=/None -sColorConversionStrategy=LeaveColorUnchanged \
     -sOutputFile=$FLYER/flyer-din-lang-entwurf-$N-druck-cmyk.pdf $TMP/c.pdf
  echo $FLYER/flyer-din-lang-entwurf-$N-druck-cmyk.pdf
done
