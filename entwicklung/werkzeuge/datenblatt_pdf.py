#!/usr/bin/env python3
"""Datenblatt für die Druckerei: Flyer DIN lang, Bordkarte Version 2 (Entwurf 6.2.2) – A4 hochkant (30.11.2026).

Zeigt die Vorderseite mit eingezeichnetem Beschnitt, Endformat, Sicherheitsabstand und Perforation,
die Rückseite und alle Angaben, die die Druckerei zusammen mit der Druckdatei braucht.
Das Ticket kommt aus projekte/avrg-flyer.html (wie flyer_pdf.py) – nichts doppelt pflegen.
Maße gemessen im Datenformat 212 × 100 mm; Angaben im Text beziehen sich auf das Endformat.
Liegt in entwicklung/, geht nie auf main.

Aufruf:  python3 entwicklung/werkzeuge/datenblatt_pdf.py
Ergebnis: assets/projekte/avrg/flyer/datenblatt-bordkarte-6-2-2.pdf und …-vorschau.png
"""
import re, subprocess, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import flyer_pdf as F  # noqa: E402

ZIEL_PDF = F.ZIEL / "datenblatt-bordkarte-6-2-2.pdf"
ZIEL_PNG = F.ZIEL / "datenblatt-bordkarte-6-2-2-vorschau.png"
DRUCKDATEI = "Flyer Bordkarte - Variante 2 Adressfeld - Druckdatei CMYK.pdf"
STAND = "30.11.2026"
B = 112      # Breite des Tickets auf dem Blatt in mm (Datenformat 212 mm)
S = B / 212  # Maßstab


def ueberlagerung():
    """Hilfslinien im Datenformat (212 × 100): Beschnitt, Endformat, Sicherheitsabstand, Perforation."""
    return f'''<svg class="db-lagen" viewBox="0 0 212 100" aria-hidden="true">
  <defs><pattern id="db-schraffur" width="1.2" height="1.2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="1.2" height="1.2" fill="#fff"/><rect width=".5" height="1.2" fill="#ed1c24"/></pattern></defs>
  <path d="M0 0H212V100H0Z M1 1V99H211V1Z" fill="url(#db-schraffur)" fill-rule="evenodd" opacity=".85"/>
  <rect x="1" y="1" width="210" height="98" fill="none" stroke="#1a1817" stroke-width=".35"/>
  <rect x="4" y="4" width="204" height="92" fill="none" stroke="#0b9fbd" stroke-width=".35" stroke-dasharray="1.6 1"/>
  <line x1="161.2" y1="0" x2="161.2" y2="100" stroke="#1a1817" stroke-width=".5" stroke-dasharray=".6 .9"/>
</svg>'''


def masslinien():
    """Bemaßung außerhalb des Tickets in mm auf dem Blatt."""
    w, h = 212 * S, 100 * S
    e = 210 * S
    return f'''<svg class="db-mass" viewBox="-14 -12 {w + 28:.2f} {h + 26:.2f}" style="width:{w + 28:.2f}mm;height:{h + 26:.2f}mm">
  <defs><marker id="db-p" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="3.2" markerHeight="3.2" orient="auto-start-reverse"><path d="M0 0L6 3L0 6z" fill="#1a1817"/></marker></defs>
  <g stroke="#1a1817" stroke-width=".25" fill="none">
    <line x1="0" y1="-7" x2="{w:.2f}" y2="-7" marker-start="url(#db-p)" marker-end="url(#db-p)"/>
    <line x1="{S:.2f}" y1="-3" x2="{S + e:.2f}" y2="-3" marker-start="url(#db-p)" marker-end="url(#db-p)"/>
    <line x1="{w + 7:.2f}" y1="0" x2="{w + 7:.2f}" y2="{h:.2f}" marker-start="url(#db-p)" marker-end="url(#db-p)"/>
    <line x1="{161.2 * S:.2f}" y1="{h + 3:.2f}" x2="{211 * S:.2f}" y2="{h + 3:.2f}" marker-start="url(#db-p)" marker-end="url(#db-p)"/>
  </g>
  <g font-family="Poppins" font-size="2.5" fill="#1a1817">
    <text x="{w / 2:.2f}" y="-8.2" text-anchor="middle"><tspan font-weight="600">Datenformat</tspan> 212 mm</text>
    <text x="{w / 2:.2f}" y="-4.2" text-anchor="middle" fill="#fff" stroke="#fff" stroke-width="1.2" paint-order="stroke"><tspan font-weight="600">Endformat</tspan> 210 mm</text>
    <text x="{w / 2:.2f}" y="-4.2" text-anchor="middle"><tspan font-weight="600">Endformat</tspan> 210 mm</text>
    <text transform="translate({w + 11:.2f} {h / 2:.2f}) rotate(90)" text-anchor="middle">100 mm (Endformat 98 mm)</text>
    <text x="{186.1 * S:.2f}" y="{h + 7.6:.2f}" text-anchor="middle">Abriss 50 mm</text>
  </g>
</svg>'''


def zeile(titel, wert):
    return f"<div><dt>{titel}</dt><dd>{wert}</dd></div>"


def main():
    t = F.QUELLE.read_text(encoding="utf-8")
    symbole = "".join(re.findall(r'(<svg width="0" height="0".*?</svg>)', t, re.S))
    stil = re.search(r"<style>(.*?)</style>", t, re.S).group(1).replace("@import url('/assets/fonts/fonts.css');", "")
    vorne, hinten = F.entwurf(t, "6.2.2")
    basis = "file://" + str(F.ROOT)
    format_ = [zeile("Endformat", "210 × 98 mm, quer"), zeile("Datenformat", "212 × 100 mm – 1 mm Beschnitt rundum"),
               zeile("Sicherheitsabstand", "3 mm innerhalb des Endformats"),
               zeile("Seiten", "Seite 1 Vorderseite, Seite 2 Rückseite – wenden über die lange Kante")]
    farbe = [zeile("Farbmodus", "CMYK, Profil Coated FOGRA39 (ISO 12647-2)"), zeile("Rot", "C0 M95 Y85 K0"),
             zeile("Hintergrund", "C9 M5 Y5 K0"), zeile("Schwarz und Grau", "nur Schwarz (K): K100, K72, K40, K31, K23"),
             zeile("Gesamtfarbauftrag", "Flächen max. 180 %, Foto max. 326 %")]
    inhalt = [zeile("Texte", "in Vektorpfade umgewandelt, keine Schriften nötig"),
              zeile("Grafiken", "Logo, Symbole, Haken und QR-Code als Vektor"),
              zeile("Foto", "1 Bild auf der Rückseite, 300 ppi, CMYK"),
              zeile("QR-Code", "20,8 × 20,8 mm, führt auf avrg.sofortsichtbar.de/sv-owen")]
    weiter = [zeile("Perforation", "senkrecht, 50 mm vom rechten Rand der Vorderseite – Abriss 50 × 98 mm"),
              zeile("Adressfeld", "leer, 74,7 × 32,6 mm; 9 mm von links, 62,4 mm von oben (Endformat)"),
              zeile("Abstimmen", "Papier, Grammatur, Auflage, Veredelung und Perforationswerkzeug mit der Druckerei")]

    def block(titel, zeilen):
        return f'<section class="db-block"><h3>{titel}</h3><dl>{"".join(zeilen)}</dl></section>'

    legende = ('<ul class="db-legende">'
               '<li><i class="l-beschnitt"></i>Beschnitt – 1 mm rundum, wird abgeschnitten</li>'
               '<li><i class="l-end"></i>Endformat – Schnittkante</li>'
               '<li><i class="l-sicher"></i>Sicherheitsabstand – 3 mm, Text und Logos bleiben innen</li>'
               '<li><i class="l-perf"></i>Perforation – Abriss</li></ul>')
    html = f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Datenblatt Bordkarte · SV Owen</title>
<link rel="stylesheet" href="{basis}/assets/fonts/fonts.local.css">
<style>{stil}
@page{{size:210mm 297mm;margin:0}}
html,body{{margin:0;padding:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.db{{width:210mm;height:297mm;box-sizing:border-box;padding:12mm 15mm 9mm;display:flex;flex-direction:column;font-family:'Poppins',sans-serif;color:#1a1817;background:#fff}}
.db *{{box-shadow:none!important;filter:none!important;text-shadow:none!important}}
.db-kopf{{display:flex;justify-content:space-between;align-items:flex-start;gap:10mm}}
.db-kicker{{margin:0;font-size:7.5pt;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:#6f6a64}}
.db h1{{margin:2mm 0 0;font-family:'Lora',Georgia,serif;font-weight:700;font-size:22pt;line-height:1.1;letter-spacing:-.02em}}
.db-lead{{margin:2.5mm 0 0;font-size:9pt;line-height:1.45;color:#3d3a37;max-width:125mm}}
.db-logo{{height:9mm}}
.db-bild{{position:relative;margin:3mm auto 0;width:{212 * S + 28:.2f}mm}}
.db-bild .db-mass{{display:block}}
.db-ticket{{position:absolute;left:14mm;top:12mm;width:{212 * S:.2f}mm;height:{100 * S:.2f}mm}}
.db-ticket .fl{{width:{212 * S:.2f}mm;height:{100 * S:.2f}mm;aspect-ratio:auto;box-shadow:none;overflow:hidden}}
.db-ticket .db-lagen{{position:absolute;inset:0;width:100%;height:100%;z-index:5}}
.db-unter{{margin:.5mm 0 0;text-align:center;font-size:7.5pt;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:#6f6a64}}
.db-legende{{list-style:none;margin:2mm 0 0;padding:0;display:flex;flex-wrap:wrap;justify-content:center;gap:1.5mm 6mm;font-size:7.5pt;color:#3d3a37}}
.db-legende li{{display:flex;align-items:center;gap:1.8mm}}
.db-legende i{{display:inline-block;width:6mm;height:3mm}}
.l-beschnitt{{background:repeating-linear-gradient(45deg,#ed1c24 0 .5mm,#fff .5mm 1.2mm)}}
.l-end{{border:.35mm solid #1a1817;box-sizing:border-box}}
.l-sicher{{border:.35mm dashed #0b9fbd;box-sizing:border-box}}
.l-perf{{border-left:.5mm dotted #1a1817;width:3mm!important}}
.db-hinten{{margin:3mm auto 0;width:{212 * S:.2f}mm}}
.db-hinten .fl{{width:{212 * S:.2f}mm;height:{100 * S:.2f}mm;aspect-ratio:auto;box-shadow:none;overflow:hidden;outline:.25mm solid #d9d5cf}}
.db-daten{{display:grid;grid-template-columns:1fr 1fr;gap:2.5mm 8mm;margin-top:3.5mm;padding-top:3mm;border-top:.4mm solid #1a1817}}
.db-block h3{{margin:0 0 1.5mm;font-family:'Lora',Georgia,serif;font-weight:700;font-size:10.5pt}}
.db-block dl{{margin:0;display:grid;gap:.7mm}}
.db-block dl div{{display:grid;grid-template-columns:26mm 1fr;gap:3mm;font-size:7.4pt;line-height:1.32}}
.db-block dt{{font-weight:600;color:#1a1817}}
.db-block dd{{margin:0;color:#3d3a37}}
.db-uebergabe{{margin-top:auto;padding:3mm 4.5mm;border-radius:2mm;background:#f3f1ee;font-size:7.8pt;line-height:1.45;color:#1a1817}}
.db-uebergabe b{{font-weight:600}}
.db-fuss{{margin-top:3mm;display:flex;justify-content:space-between;font-size:6.8pt;color:#6f6a64}}
</style></head><body>{symbole}
<div class="db">
  <header class="db-kopf"><div><p class="db-kicker">Datenblatt für die Druckerei · Flyer DIN lang</p>
    <h1>Klarheits-Ticket als Bordkarte</h1>
    <p class="db-lead">Finale Fassung mit Adressfeld. Das Blatt geht zusammen mit der Druckdatei an die Druckerei und zeigt, was gedruckt, geschnitten und perforiert wird.</p></div>
    <img class="db-logo" src="/assets/projekte/avrg/sv-owen-logo.svg" alt="SV Owen"></header>
  <div class="db-bild">{masslinien()}<div class="db-ticket">{vorne}{ueberlagerung()}</div></div>
  <p class="db-unter">Seite 1 · Vorderseite</p>
  {legende}
  <div class="db-hinten">{hinten}</div>
  <p class="db-unter">Seite 2 · Rückseite – Abriss links, hinter dem Abriss der Vorderseite</p>
  <div class="db-daten">{block("Format", format_)}{block("Farbe", farbe)}{block("Inhalt der Datei", inhalt)}{block("Weiterverarbeitung", weiter)}</div>
  <div class="db-uebergabe"><b>An die Druckerei geben:</b> die Druckdatei „{DRUCKDATEI}“ und dieses Datenblatt. Vor dem Auflagendruck bitte einen Proof oder digitalen Andruck zur Freigabe anfordern.</div>
  <footer class="db-fuss"><span>Stand {STAND} · Druckdatei erstellt von der empiria GmbH</span><span>Fragen zur Datei: Daniel Ströbel · daniel.stroebel@empiria.de</span></footer>
</div></body></html>"""
    html = re.sub(r'(src|href)="/', rf'\1="{basis}/', html)
    F.BUILD.mkdir(exist_ok=True)
    src = F.BUILD / "datenblatt-6-2-2.html"
    src.write_text(html, encoding="utf-8")
    subprocess.run([F.CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    f"--print-to-pdf={ZIEL_PDF}", "--virtual-time-budget=8000", "file://" + str(src)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["pdftoppm", "-r", "90", "-png", "-singlefile", str(ZIEL_PDF), str(ZIEL_PNG.with_suffix(""))], check=True)
    print(ZIEL_PDF.relative_to(F.ROOT)); print(ZIEL_PNG.relative_to(F.ROOT))


if __name__ == "__main__":
    main()
