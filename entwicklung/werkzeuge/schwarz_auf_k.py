"""Sparkassen-Rot (Daniel, 30.11.2026): Jedes Rot (C und K nahe 0, M und Y hoch) wird fest auf C0 M100 Y95 K0 gesetzt –
CMYK-Näherung von HKS 13 (viaprinto). Verbindlicher Wert steht im Illustrator-Farbbuch „HKS K Process“.

Dunkle, fast neutrale CMYK-Töne in einer UNKOMPRIMIERTEN PDF auf reines Schwarz (K) setzen –
Ersatz mit gleicher Byte-Länge (mit Leerzeichen aufgefüllt), damit Längen und Querverweise gültig bleiben.
Helle Hintergrundfläche und Rot bleiben. Ziel-K nach gleicher Helligkeit (L*) wie in FOGRA39."""
import re, sys
def lstern(c, m, y, k):
    r, g, b = [(1 - x) * (1 - k) for x in (c, m, y)]
    lin = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    Y = .2126 * lin(r) + .7152 * lin(g) + .0722 * lin(b)
    return 116 * (Y ** (1 / 3) if Y > .008856 else 7.787 * Y + 16 / 116) - 16
TAB = [(100, 0), (82, .2), (66, .4), (50, .6), (33, .8), (16, 1.0)]
def k_fuer(L):
    if L <= 16: return 1.0
    for (l1, k1), (l2, k2) in zip(TAB, TAB[1:]):
        if l2 <= L <= l1: return round(k1 + (k2 - k1) * (l1 - L) / (l1 - l2), 2)
    return 0.0
d = open(sys.argv[1], 'rb').read(); prot = {}
def f(mo):
    alt = mo.group(1); c, m, y, k = map(float, alt.split())
    L = lstern(c, m, y, k)
    if c < .06 and k < .06 and m > .85 and y > .7:
        neu = b"0 1 0.95 0"; prot[alt.decode()] = neu.decode()
        return neu.ljust(len(alt)) + mo.group(2)
    if max(c, m, y) - min(c, m, y) <= .15 and L < 88:
        neu = f"0 0 0 {k_fuer(L):g}".encode(); prot[alt.decode()] = neu.decode()
        assert len(neu) <= len(alt)
        return neu.ljust(len(alt)) + mo.group(2)
    return mo.group(0)
n = re.sub(rb'(?<![\d.])(\d*\.?\d+ \d*\.?\d+ \d*\.?\d+ \d*\.?\d+)( (?:k|K)\b)', f, d)
assert len(n) == len(d)
open(sys.argv[2], 'wb').write(n)
for a, b in sorted(prot.items()): print(f"{a}  →  {b}")
