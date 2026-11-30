#!/usr/bin/env python3
"""Datenblatt für die Druckerei: Flyer DIN lang, Bordkarte Version 2 (Entwurf 6.2.2) – A4 quer (30.11.2026).

Neu aufgebaut nach Daniels Kritik („alles vollgeknallt, keiner kapiert, um was es geht“):
- Querformat, Vorder- und Rückseite nebeneinander, gleich groß, gleich bemaßt
- Beschnitt als roter Rand drumherum (Beschnittzone aufgehellt), Schnittkante schwarz, Sicherheitsabstand gestrichelt
- Legende darunter, unten nur drei kurze Blöcke: Format · Farbe · Weiterverarbeitung (ohne „Inhalt der Datei“)
- viel Luft: wenige Größen, klare Reihenfolge Überschrift → Bild → Legende → Angaben → Übergabe

Das Ticket kommt aus projekte/avrg-flyer.html (wie flyer_pdf.py) – nichts doppelt pflegen.
Maße gemessen im Datenformat 212 × 100 mm; Angaben im Text beziehen sich auf das Endformat. Liegt in entwicklung/, geht nie auf main.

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
B = 104          # Breite eines Tickets auf dem Blatt in mm (Datenformat 212 mm)
S = B / 212      # Maßstab
ROT, TINTE, GRAU, TUERKIS = "#EE0000", "#1a1817", "#6f6a64", "#0b9fbd"


def lagen(perf_x):
    """Hilfslinien im Datenformat (212 × 100): Beschnitt aufgehellt mit rotem Rand, Schnittkante, Sicherheitsabstand, Perforation."""
    return f'''<svg class="db-lagen" viewBox="0 0 212 100" aria-hidden="true">
  <path d="M0 0H212V100H0Z M1 1V99H211V1Z" fill="#fff" fill-opacity=".55" fill-rule="evenodd"/>
  <rect x=".35" y=".35" width="211.3" height="99.3" fill="none" stroke="{ROT}" stroke-width=".7"/>
  <rect x="1" y="1" width="210" height="98" fill="none" stroke="{TINTE}" stroke-width=".3"/>
  <rect x="4" y="4" width="204" height="92" fill="none" stroke="{TUERKIS}" stroke-width=".35" stroke-dasharray="1.6 1"/>
  <line x1="{perf_x}" y1="1" x2="{perf_x}" y2="99" stroke="{TINTE}" stroke-width=".55" stroke-dasharray=".5 .9"/>
</svg>'''


def pfeil(x1, y1, x2, y2):
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" marker-start="url(#db-p)" marker-end="url(#db-p)"/>'


def bemassung(abriss_rechts, mit_hoehe=True):
    """Bemaßung um ein Ticket (in mm auf dem Blatt): Breite oben, Höhe links, Abriss unten."""
    w, h = 212 * S, 100 * S
    ax1, ax2 = ((161.2 * S, 211 * S) if abriss_rechts else (1 * S, 51.2 * S))
    return f'''<svg class="db-mass" viewBox="-9 -11 {w + 9:.2f} {h + 23:.2f}" style="width:{w + 9:.2f}mm;height:{h + 23:.2f}mm">
  <defs><marker id="db-p" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="3" markerHeight="3" orient="auto-start-reverse"><path d="M0 0L6 3L0 6z" fill="{TINTE}"/></marker></defs>
  <g stroke="{TINTE}" stroke-width=".22" fill="none">{pfeil(1 * S, -4, 211 * S, -4)}{pfeil(-4, 1 * S, -4, 99 * S) if mit_hoehe else ""}{pfeil(ax1, h + 4, ax2, h + 4)}</g>
  <g font-family="Poppins" font-size="2.6" fill="{TINTE}">
    <text x="{w / 2:.2f}" y="-6"  text-anchor="middle">210 mm</text>
    {f'<text transform="translate(-5.6 {h / 2:.2f}) rotate(-90)" text-anchor="middle">98 mm</text>' if mit_hoehe else ""}
    <text x="{(ax1 + ax2) / 2:.2f}" y="{h + 8.6:.2f}" text-anchor="middle">Abriss 50 mm</text>
  </g>
</svg>'''


def angaben(titel, zeilen):
    z = "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in zeilen)
    return f'<section class="db-block"><h3>{titel}</h3><ul>{z}</ul></section>'


def main():
    t = F.QUELLE.read_text(encoding="utf-8")
    symbole = "".join(re.findall(r'(<svg width="0" height="0".*?</svg>)', t, re.S))
    stil = re.search(r"<style>(.*?)</style>", t, re.S).group(1).replace("@import url('/assets/fonts/fonts.css');", "")
    vorne, hinten = F.entwurf(t, "6.2.2")
    basis = "file://" + str(F.ROOT)

    def ticket(seite, perf_x, abriss_rechts, titel, unter):
        return (f'<figure class="db-seite"><div class="db-bild">{bemassung(abriss_rechts, abriss_rechts)}'
                f'<div class="db-ticket">{seite}{lagen(perf_x)}</div></div>'
                f'<figcaption><b>{titel}</b><span>{unter}</span></figcaption></figure>')

    legende = ('<ul class="db-legende">'
               f'<li><i style="border:.7mm solid {ROT}"></i><span><b>Beschnitt</b> 1 mm rundum, wird abgeschnitten</span></li>'
               f'<li><i style="border:.35mm solid {TINTE}"></i><span><b>Endformat</b> Schnittkante, 210 × 98 mm</span></li>'
               f'<li><i style="border:.35mm dashed {TUERKIS}"></i><span><b>Sicherheitsabstand</b> 3 mm, Texte bleiben innen</span></li>'
               f'<li><i class="perf"></i><span><b>Perforation</b> 50 mm vom Rand</span></li></ul>')
    bloecke = (angaben("Format", [("Endformat", "210 × 98 mm, quer"), ("Datenformat", "212 × 100 mm inkl. Beschnitt"),
                                  ("Seiten", "2 – gewendet über die lange Kante")])
               + angaben("Farbe", [("Farbmodus", "CMYK, Coated FOGRA39"), ("Rot", "C0 M100 Y95 K0 (Sparkassen-Rot)"),
                                   ("Schwarz und Grau", "nur Schwarz (K)")])
               + angaben("Weiterverarbeitung", [("Perforation", "senkrecht, Abriss 50 × 98 mm"),
                                                ("Adressfeld", "leer, 74,7 × 32,6 mm"),
                                                ("Mit der Druckerei", "Papier, Auflage, Veredelung"), ("Vor dem Druck", "Proof zur Freigabe")]))
    html = f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Datenblatt Bordkarte · SV Owen</title>
<link rel="stylesheet" href="{basis}/assets/fonts/fonts.local.css">
<style>{stil}
@page{{size:297mm 210mm;margin:0}}
html,body{{margin:0;padding:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.db{{width:297mm;height:210mm;box-sizing:border-box;padding:14mm 20mm 11mm;display:flex;flex-direction:column;font-family:'Poppins',sans-serif;color:{TINTE};background:#fff}}
.db *{{box-shadow:none!important;filter:none!important;text-shadow:none!important}}
.db-kopf{{display:flex;justify-content:space-between;align-items:flex-start}}
.db-kicker{{margin:0;font-size:7.5pt;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:{GRAU}}}
.db h1{{margin:2.5mm 0 0;font-family:'Lora',Georgia,serif;font-weight:700;font-size:24pt;line-height:1.1;letter-spacing:-.02em}}
.db-lead{{margin:3mm 0 0;font-size:10pt;line-height:1.5;color:#3d3a37;max-width:150mm}}
.db-logo{{height:10mm;margin-top:1mm}}
.db-tickets{{display:flex;justify-content:space-between;align-items:flex-start;margin-top:7mm}}
.db-seite{{margin:0}}
.db-bild{{position:relative;width:{212 * S + 9:.2f}mm}}
.db-mass{{display:block}}
.db-ticket{{position:absolute;left:9mm;top:11mm;width:{212 * S:.2f}mm;height:{100 * S:.2f}mm}}
.db-ticket .fl{{width:{212 * S:.2f}mm;height:{100 * S:.2f}mm;aspect-ratio:auto;box-shadow:none;overflow:hidden}}
.db-lagen{{position:absolute;inset:0;width:100%;height:100%;z-index:5}}
.db-seite figcaption{{margin:1.5mm 0 0 9mm;display:flex;gap:2.5mm;align-items:baseline;font-size:8.5pt;color:{GRAU}}}
.db-seite figcaption b{{font-weight:600;color:{TINTE};letter-spacing:.1em;text-transform:uppercase;font-size:7.5pt}}
.db-legende{{list-style:none;margin:5mm 0 0;padding:4.5mm 0 0 9mm;border-top:.3mm solid #e2ded8;display:flex;justify-content:space-between;gap:6mm;font-size:8.5pt;line-height:1.35;color:#3d3a37}}
.db-legende li{{display:flex;align-items:center;gap:3mm}}
.db-legende i{{flex:none;display:block;width:9mm;height:5mm;box-sizing:border-box}}
.db-legende i.perf{{width:5mm;border-left:.55mm dotted {TINTE}}}
.db-legende b{{display:block;font-weight:600;color:{TINTE}}}
.db-angaben{{display:grid;grid-template-columns:repeat(3,1fr);gap:12mm;margin-top:auto;padding:7mm 0 0 9mm}}
.db-block h3{{margin:0 0 2.5mm;font-family:'Lora',Georgia,serif;font-weight:700;font-size:12pt}}
.db-block ul{{list-style:none;margin:0;padding:0;display:grid;gap:1.6mm}}
.db-block li{{display:grid;grid-template-columns:28mm 1fr;gap:3mm;font-size:8.5pt;line-height:1.4}}
.db-block li b{{font-weight:600}}
.db-block li span{{color:#3d3a37}}
.db-fuss{{display:flex;justify-content:space-between;align-items:baseline;gap:10mm;margin-top:7mm;padding:4mm 0 0 9mm;border-top:.3mm solid #e2ded8;font-size:8pt;color:{GRAU}}}
.db-fuss b{{color:{TINTE};font-weight:600}}
</style></head><body>{symbole}
<div class="db">
  <header class="db-kopf"><div><p class="db-kicker">Datenblatt für die Druckerei · Flyer DIN lang</p>
    <h1>Klarheits-Ticket als Bordkarte</h1>
    <p class="db-lead">So wird gedruckt, geschnitten und perforiert. Dieses Blatt geht zusammen mit der Druckdatei an die Druckerei.</p></div>
    <img class="db-logo" src="/assets/projekte/avrg/sv-owen-logo.svg" alt="SV Owen"></header>
  <div class="db-tickets">
    {ticket(vorne, 161.2, True, "Vorderseite", "Seite 1 der Druckdatei")}
    {ticket(hinten, 51.2, False, "Rückseite", "Seite 2 – gewendet über die lange Kante")}
  </div>
  {legende}
  <div class="db-angaben">{bloecke}</div>
  <footer class="db-fuss"><span><b>An die Druckerei:</b> „{DRUCKDATEI}“ und dieses Datenblatt.</span>
    <span>Stand {STAND} · Daniel Ströbel, empiria GmbH</span></footer>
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
