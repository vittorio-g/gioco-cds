"""
La scatola di Collocamento: una scatola a ribalta classica, da mazzo di carte, su un A4 orizzontale.

    py -3 grafica/scatola.py

Scrive grafica/stampa/collocamento_scatola_A.pdf e _B.pdf (al 100%, solo fronte: le due versioni del
confronto A/B, che cambiano solo per l'elenco del contenuto e la lettera; grafica/pnp.py le mette anche in
fondo al print and play della versione) e
grafica/stampa/taglio/collocamento_scatola_taglio.svg, più un'anteprima con le linee sovrapposte.

Per il laser di aira è il lavoro 11 (registrato da LASER il 10/11/2026): sul fronte tre marker ArUco da
12 mm (33, 34, 35) nei bordi liberi a destra e a sinistra della fustella, dalla pagina
grafica/stampa/segni/lavoro_11_segni.svg; niente crocini. Il file di taglio ha il gruppo CUT (contorno
della fustella, #c62828) e il gruppo MARK con le sole pieghe (#1e88e5), che il laser incide leggere e
continue prima del taglio; LASER lo copia in laser-designs come lavoro_11_taglio.svg.

Dentro ci vanno il regolamento (libretto formato carta) e le carte plastificate: 120 carte, 4 carte riassunto e, dal playtest
di novembre 2026, 12 carte evento (i token non ci sono più). Vittorio plastifica con buste da 2 x 75 micron
(75 per foglio, 150 la busta intera): misurate, le carte fanno circa 0,32 mm l'una, quindi le 136 carte
fanno circa 43,5 mm. La scatola stampata il 28/10 era da 44, per 124 carte e 4 token; ora è da 45
(PROFONDITA), con le linguette da 10 invece che da 11 perché la fustella stia ancora nell'A4: ci sta con
almeno 4,5 mm di margine finché 2 x (LINGUETTA + PROFONDITA) + ALTO non supera 201 mm. Le linguette
restano dentro la scatola: se la stampante ne perde l'abbondanza non si vede.

La scatola non si plastifica: sono tre fogli incollati uno sull'altro, la stampa sopra e due cartoncini
sotto, e si tagliano insieme al laser.

Linguette a tutta larghezza fino allo spigolo, con i lati a quarto di cerchio (senza i gradini di
scarico ai lati, che a Vittorio non piacevano); alette dei fianchi con gli angoli tondi.

Chiusura "reverse tuck": il coperchio è attaccato al retro e si infila davanti, dove c'è la tacca per
il pollice; il fondo è attaccato al fronte e si infila dietro. La linguetta di colla sta sul retro.
Stile delle carte (proposta B): fronte petrolio come la copertina del regolamento, retro panna.
"""
import math
import sys
from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageFilter

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import carte_nuove as cn  # noqa: E402
import segni_laser  # noqa: E402
from carte_nuove import BAHN, BIANCO, MAGENTA, PANNA, PETROLIO, ROSA, font, larghezza, scrivi  # noqa: E402

STAMPA = QUI / "stampa"
TAGLIO = STAMPA / "taglio"

# ---------------------------------------------------------------- misure, in mm
LARGO = 65         # fronte e retro: carte da 63 mm più un millimetro per parte
ALTO = 90          # carte da 88 mm più un millimetro sopra e sotto
PROFONDITA = 45    # i fianchi: 136 carte plastificate, circa 43,5 mm, più un po' di gioco
# (col regolamento dentro, un libretto formato carta di 24 pagine, Vittorio resta a 45: nella prova avanzava spazio, 10/11/2026)
LINGUETTA = 10     # la parte che si infila, sopra e sotto: lingua tonda, lati a quarto di cerchio
COLLA = 12         # la linguetta da incollare
ALETTA = 20        # le alette parapolvere sopra e sotto i fianchi
R_ALETTA = 6       # gli angoli tondi delle alette
SMUSSO = 5         # gli angoli smussati della linguetta di colla
POLLICE = 9        # raggio della tacca sul fronte
ABB = 2            # abbondanza della stampa oltre il taglio
FOGLIO = (297, 210)
LAVORO = 11       # il lavoro di aira laser: marker e taglio della scatola

larghezza_tot = COLLA + 2 * LARGO + 2 * PROFONDITA
altezza_tot = 2 * (LINGUETTA + PROFONDITA) + ALTO
X0 = (FOGLIO[0] - larghezza_tot) / 2
Y0 = (FOGLIO[1] - altezza_tot) / 2
if Y0 < 4.5:
    raise SystemExit(f"Con una profondità di {PROFONDITA} mm la scatola non sta nell'A4 con i margini")

# le colonne e le righe della fustella
xb = X0 + COLLA            # retro
xs1 = xb + LARGO           # fianco sinistro (visto dal fronte)
xf = xs1 + PROFONDITA      # fronte
xs2 = xf + LARGO           # fianco destro
xe = xs2 + PROFONDITA      # bordo destro
yt0 = Y0                   # punta della linguetta del coperchio
yt1 = yt0 + LINGUETTA      # coperchio
yb0 = yt1 + PROFONDITA     # bordo alto del corpo
yb1 = yb0 + ALTO           # bordo basso del corpo
ybb = yb1 + PROFONDITA     # fondo
ybt = ybb + LINGUETTA      # punta della linguetta del fondo


# ---------------------------------------------------------------- la fustella
def linguetta(xa, xz, y_attacco, y_punta):
    """La parte che si infila, percorsa da xa a xz: parte dallo spigolo, a tutta larghezza, e i due
    lati sono quarti di cerchio grandi quanto la linguetta: una lingua tonda.

    Il coperchio si percorre da sinistra a destra con la punta in alto, il fondo da destra a sinistra
    con la punta in basso: sono la stessa forma girata di 180 gradi, quindi gli archi girano nello
    stesso verso.
    """
    r = abs(y_attacco - y_punta)
    h = 1 if xz > xa else -1               # verso di percorrenza
    return (f"A {r} {r} 0 0 1 {xa + h * r:.2f} {y_punta:.2f} L {xz - h * r:.2f} {y_punta:.2f} "
            f"A {r} {r} 0 0 1 {xz:.2f} {y_attacco:.2f}")


def aletta(xa, xz, y_attacco, y_punta, primo_lato=True):
    """Un'aletta parapolvere percorsa da xa a xz, con gli angoli tondi.

    Senza il primo lato quando quel lato è già tagliato da un'altra parte (il bordo del coperchio o del fondo).
    """
    r = R_ALETTA
    h = 1 if xz > xa else -1
    v = 1 if y_punta < y_attacco else -1
    inizio = f"M {xa} {y_attacco} L {xa} {y_punta + v * r:.2f}" if primo_lato else f"M {xa} {y_punta + v * r:.2f}"
    return (f"{inizio} A {r} {r} 0 0 1 {xa + h * r:.2f} {y_punta} L {xz - h * r:.2f} {y_punta} "
            f"A {r} {r} 0 0 1 {xz} {y_punta + v * r:.2f} L {xz} {y_attacco}")


def tagli():
    t = []
    # linguetta di colla, a sinistra del retro
    t.append(f"M {xb} {yb0} L {X0} {yb0 + SMUSSO} L {X0} {yb1 - SMUSSO} L {xb} {yb1}")
    # bordo basso del retro
    t.append(f"M {xb} {yb1} L {xs1} {yb1}")
    # coperchio e la sua linguetta, sopra il retro
    t.append(f"M {xb} {yb0} L {xb} {yt1} " + linguetta(xb, xs1, yt1, yt0) + f" L {xs1} {yb0}")
    # aletta alta del fianco sinistro (il lato sinistro è già il taglio del coperchio)
    a = yb0 - ALETTA
    t.append(aletta(xs1, xf, yb0, a, primo_lato=False))
    # bordo alto del fronte, con la tacca per il pollice
    c = xf + LARGO / 2
    t.append(f"M {xf} {yb0} L {c - POLLICE} {yb0} A {POLLICE} {POLLICE} 0 0 0 {c + POLLICE} {yb0} L {xs2} {yb0}")
    # aletta alta del fianco destro e bordo destro
    t.append(aletta(xs2, xe, yb0, a) + f" L {xe} {yb1}")
    # aletta bassa del fianco destro (il lato sinistro è il taglio del fondo)
    b = yb1 + ALETTA
    t.append(aletta(xe, xs2, yb1, b).rsplit(" L ", 1)[0])
    # fondo e la sua linguetta, sotto il fronte
    t.append(f"M {xs2} {yb1} L {xs2} {ybb} " + linguetta(xs2, xf, ybb, ybt) + f" L {xf} {yb1}")
    # aletta bassa del fianco sinistro (il lato destro è il taglio del fondo)
    t.append(aletta(xf, xs1, yb1, b, primo_lato=False))
    return t


def pieghe():
    p = [f"M {x} {yb0} L {x} {yb1}" for x in (xb, xs1, xf, xs2)]          # i quattro spigoli e la colla
    p.append(f"M {xb} {yb0} L {xs1} {yb0}")                                  # retro | coperchio
    p.append(f"M {xb} {yt1} L {xs1} {yt1}")                                  # coperchio | linguetta
    p.append(f"M {xf} {yb1} L {xs2} {yb1}")                                  # fronte | fondo
    p.append(f"M {xf} {ybb} L {xs2} {ybb}")                                  # fondo | linguetta
    for xa, xz in ((xs1, xf), (xs2, xe)):                                    # fianchi | alette
        p.append(f"M {xa} {yb0} L {xz} {yb0}")
        p.append(f"M {xa} {yb1} L {xz} {yb1}")
    return p


def svg():
    """Il file di taglio di aira laser: CUT = contorno della fustella, MARK = pieghe da incidere leggere."""
    w, h = FOGLIO
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">\n'
            f'<!-- lavoro {LAVORO}: scatola di Collocamento. Coordinate del foglio A4 orizzontale (fronte); aira laser lo '
            'porta sulla macchina dai marker. MARK = pieghe, incise leggere prima del taglio. Scritto da '
            'gioco-cds/grafica/scatola.py. -->\n'
            '<g id="CUT">\n'
            + "".join(f'<path d="{d}" fill="none" stroke="#c62828" stroke-width="0.2"/>\n' for d in tagli())
            + '</g>\n<g id="MARK">\n'
            + "".join(f'<path d="{d}" fill="none" stroke="#1e88e5" stroke-width="0.2"/>\n' for d in pieghe())
            + '</g>\n</svg>\n')


# ---------------------------------------------------------------- la grafica
def P(mm):
    return round(mm * cn.PX)


def campitura(d, x0, y0, x1, y1, colore, lati=""):
    """Un rettangolo di colore, allargato dell'abbondanza sui lati che vengono tagliati (s, d, a, b)."""
    x0 -= ABB if "s" in lati else 0
    x1 += ABB if "d" in lati else 0
    y0 -= ABB if "a" in lati else 0
    y1 += ABB if "b" in lati else 0
    d.rectangle([P(x0), P(y0), P(x1) - 1, P(y1) - 1], fill=colore)


def stampa_illustrazione(n, lato_mm, angolo):
    """L'illustrazione originale di una Persona, intera (il volto non si taglia), come una stampa:
    bordo bianco, ombra, un po' storta. Come le illustrazioni sulle carte nello stile B."""
    im = Image.open(QUI / "illustrazioni" / "lav" / f"{n}.png").convert("RGBA").resize((P(lato_mm), P(lato_mm)), Image.LANCZOS)
    im = cn.con_bordo(im, P(1.1), BIANCO)
    bordo = P(2)
    ombra = Image.new("RGBA", (im.width + 2 * bordo, im.height + 2 * bordo), (0, 0, 0, 0))
    ombra.paste(Image.new("RGBA", im.size, (0, 0, 0, 120)), (bordo, bordo + P(0.7)))
    ombra = ombra.filter(ImageFilter.GaussianBlur(P(0.8)))
    ombra.alpha_composite(im, (bordo, bordo))
    return ombra.rotate(angolo, resample=Image.BICUBIC, expand=True)


def pannello(larghezza_mm, altezza_mm):
    im = Image.new("RGBA", (P(larghezza_mm), P(altezza_mm)), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def chip(testo, pt, fondo, colore, angolo):
    f = font(BAHN, pt, "Bold Condensed")
    spazio = cn.PT(pt) * 0.16
    w = larghezza(testo, f, spazio) + P(5)
    h = cn.PT(pt) * 1.9
    im = Image.new("RGBA", (round(w), round(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=P(1), fill=fondo)
    scrivi(d, im.width / 2, im.height / 2 + cn.PT(pt) * 0.36, testo, f, colore, spazio, "ms")
    return im.rotate(angolo, resample=Image.BICUBIC, expand=True)


def incolla_centro(tela, im, cx, cy):
    tela.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))


LOGHI = {
    # il logo del Centro di Solidarietà della Compagnia delle Opere Liguria: i due azzurri e i grigi originali
    # stonavano sul panna (Vittorio, 10/11/2026: «rimanipolalo pure a seconda di come sta meglio»)
    "cds": ("logo_cds.svg", ("#065D8F", "#2C9ED2", "#38444F", "#868788")),
    # il logo Intesa Sanpaolo, per il contributo del Fondo di beneficenza: senza il riquadro verde, «che rovina
    # l'estetica», e con un colore della palette (Vittorio, 10/11/2026)
    "isp": ("logo_intesa_sanpaolo.svg", ("#000000",)),
}


def logo_svg(nome, colore=PETROLIO):
    """Il logo come testo SVG, tutto in un colore della palette: lo usano la scatola e il libretto del regolamento
    (pitch/figure.py lo copia in pitch/img/)."""
    file, originali = LOGHI[nome]
    svg = (QUI / "dati" / file).read_text(encoding="utf-8")
    for c in originali:
        svg = svg.replace(f'fill="{c}"', f'fill="{colore}"')
    return svg


def logo_cds(larghezza_mm):
    return svg_immagine(logo_svg("cds"), larghezza_mm)


def logo_isp(larghezza_mm):
    return svg_immagine(logo_svg("isp"), larghezza_mm)


def svg_immagine(svg, larghezza_mm):
    pagina = fitz.open(stream=svg.encode("utf-8"), filetype="svg")[0]
    zoom = P(larghezza_mm) / pagina.rect.width
    pix = pagina.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=True)
    return Image.frombytes("RGBA", (pix.width, pix.height), pix.samples)


# La seconda scatola stampata (novembre 2026) si distingue dalla prima del 28/10, che aveva L'Archistar: c'è scritto
# V2 e in copertina c'è un altro personaggio, La Curiosa (Vittorio, 10/11/2026). Dal 15/12/2026, col regolamento
# riscritto dopo il playtest, è la V3 (Vittorio: «Chiamala V3»), scritta anche sul retro dei due libretti
EDIZIONE = "V3"
GAME_DESIGN = "Vittorio Guerrieri, Letizia Vaccarella, Pierpaolo Paoletti"  # sul retro, come sul libretto
COPERTINA = "19"  # la Persona del fronte (prima L'Archistar, "03")
# Le informazioni del gioco sotto l'immagine: (valore grande, etichetta). Durata decisa da Vittorio il
# 28/10: 15 minuti. L'età minima non c'è ancora: si aggiunge qui, per esempio ("10+", "anni").
INFO_FRONTE = [("2-4", "partecipanti"), ("15 MIN", "gioco di carte")]


def fronte():
    """Petrolio, titolo grande; sotto la stampa della Persona di COPERTINA con le sue tre ambizioni come adesivi
    sul bordo, come sulle carte, e le informazioni del gioco divise da filetti rosa; l'edizione è in alto a destra."""
    im, d = pannello(LARGO, ALTO)
    f_et = font(BAHN, 7, "SemiBold Condensed")
    scrivi(d, P(4.5), P(6.5), "CDS", f_et, ROSA, cn.PT(7) * 0.24)
    scrivi(d, P(LARGO - 4.5), P(6.5), f"PROTOTIPO {EDIZIONE}", f_et, PANNA, cn.PT(7) * 0.2, "rs")
    f_t, righe, pt, _ = cn.adatta("COLLOCAMENTO", BAHN, 26, 14, P(LARGO - 8), 1, "Bold Condensed")
    scrivi(d, P(LARGO / 2), P(13.5) + cn.PT(pt) * 0.72, righe[0], f_t, PANNA, 0, "ms")
    barra = Image.new("RGBA", (P(20), P(1.2)), ROSA).rotate(-2, resample=Image.BICUBIC, expand=True)
    incolla_centro(im, barra, P(LARGO / 2), P(24.6))
    # la stampa, spostata a sinistra per far posto agli adesivi sul bordo destro
    lato = 43
    cx, cy = 29.5, 50.5
    incolla_centro(im, stampa_illustrazione(COPERTINA, lato, 2), P(cx), P(cy))
    for i, (k, ang) in enumerate(zip(cn.AMBIZIONI[COPERTINA], (6, -5, 4))):
        incolla_centro(im, cn.adesivo(k, 9.5, ang, 0.8), P(cx + lato / 2 + 2.2), P(cy - 12.5 + i * 12.5))
    # le informazioni del gioco: valore grande, etichetta piccola in rosa, colonne divise da un filetto
    f_v = font(BAHN, 14, "Bold Condensed")
    f_e = font(BAHN, 6, "SemiBold Condensed")
    colonna = (LARGO - 10) / len(INFO_FRONTE)
    for i, (valore, etichetta) in enumerate(INFO_FRONTE):
        x = 5 + colonna * (i + 0.5)
        scrivi(d, P(x), P(80.2), valore, f_v, PANNA, cn.PT(14) * 0.02, "ms")
        scrivi(d, P(x), P(84.6), etichetta.upper(), f_e, ROSA, cn.PT(6) * 0.22, "ms")
        if i:
            xs = P(5 + colonna * i)
            d.line([xs, P(76.2), xs, P(85.2)], fill=ROSA, width=P(0.3))
    return im


def retro(versione="A"):
    """Panna, in due blocchi divisi da un filetto rosa: sopra che cosa c'è dentro, il gioco in una frase e le sei
    competenze; sotto chi l'ha fatto (game design), il CdS e il contributo del Fondo di beneficenza di Intesa
    Sanpaolo. Per il confronto A/B la scatola ha la lettera della versione accanto a CDS, e nella B l'elenco
    non ha le carte evento. Il blocco di sotto ha posizioni fisse; nella B c'è più aria sopra gli adesivi.
    (Vittorio, 10/11/2026: «un po' tutto attaccato»; la nota sulle immagini IA è passata sul fondo.)"""
    im, d = pannello(LARGO, ALTO)
    f_et = font(BAHN, 7, "SemiBold Condensed")
    scrivi(d, P(5), P(7.5), "COLLOCAMENTO", f_et, MAGENTA, cn.PT(7) * 0.24)
    scrivi(d, P(LARGO - 5), P(7.5), f"CDS · {EDIZIONE} · {versione}", f_et, PETROLIO, cn.PT(7) * 0.2, "rs")
    scrivi(d, P(5), P(15.6), "IN QUESTA SCATOLA", font(BAHN, 13.5, "Bold Condensed"), PETROLIO)
    f_l = font(BAHN, 9.8, "Bold Condensed")
    # il regolamento ora sta nella scatola: il libretto formato carta (pitch/regolamento_carta.html)
    contenuto = (["60 carte Persona", "60 carte Ambito"] + (["12 carte evento"] if versione == "A" else [])
                 + ["4 carte riassunto", "il regolamento"])
    for i, riga in enumerate(contenuto):  # niente token
        y = 21.8 + i * 4.2
        q = Image.new("RGBA", (P(1.8), P(1.8)), ROSA).rotate(-9, resample=Image.BICUBIC, expand=True)
        incolla_centro(im, q, P(6.1), P(y - 1.2))
        scrivi(d, P(9.2), P(y), riga, f_l, PETROLIO)
    # il gioco in una frase, su due righe pari (senza una parola sola a capo)
    f_m = font(BAHN, 8.6, "SemiBold SemiCondensed")
    cn.paragrafo(d, P(5), P(y + 5.8), ["Forma le persone,", "trova a ciascuna il lavoro giusto."], f_m, PETROLIO,
                 cn.PT(8.6) * 1.22)
    for i, sigla in enumerate(("MA", "DI", "CO", "OR", "CR", "RI")):
        incolla_centro(im, cn.adesivo(sigla, 6.6, (-6, 4, -3, 5, -4, 3)[i], 0.6), P(8.6 + i * 9.56), P(55))
    # il filetto che divide il gioco dai crediti
    d.line([P(5), P(61.4), P(LARGO - 5), P(61.4)], fill=ROSA, width=P(0.3))
    # i crediti: game design, il CdS, il Fondo di beneficenza; i due loghi in petrolio, l'ultima riga a 3 mm
    # dalla piega del fondo
    f_lab = font(BAHN, 5.6, "SemiBold Condensed")
    f_c = font(BAHN, 5.8, "SemiCondensed")
    scrivi(d, P(5), P(65.2), "GAME DESIGN", f_lab, MAGENTA, cn.PT(5.6) * 0.2)
    scrivi(d, P(5), P(68.0), GAME_DESIGN, f_c, PETROLIO)
    scrivi(d, P(5), P(72.2), "Dalla quotidiana esperienza del", f_c, PETROLIO)
    cds = logo_cds(32)
    im.alpha_composite(cds, (P(5), P(73.2)))
    scrivi(d, P(5), P(83.4), "Con il contributo del", f_c, PETROLIO)
    scrivi(d, P(5), P(85.6), "Fondo di beneficenza di", f_c, PETROLIO)
    isp = logo_isp(28)
    im.alpha_composite(isp, (P(LARGO - 5) - isp.width, P(85.8) - isp.height))
    return im


def titolo_verticale(larghezza_mm, altezza_mm, fondo, colore, sotto=None):
    """Un fianco: il titolo in verticale, da leggere dal basso verso l'alto."""
    im, d = pannello(altezza_mm, larghezza_mm)  # disegnato in orizzontale, poi ruotato
    f_t, righe, pt, _ = cn.adatta("COLLOCAMENTO", BAHN, 40, 16, P(altezza_mm - 14), 1, "Bold Condensed")
    yb = P(larghezza_mm / 2) + cn.PT(pt) * 0.36 - (P(3.2) if sotto else 0)
    scrivi(d, P(altezza_mm / 2), yb, righe[0], f_t, colore, 0, "ms")
    if sotto:
        f_s = font(BAHN, 7.5, "SemiBold Condensed")
        scrivi(d, P(altezza_mm / 2), yb + P(7.4), sotto, f_s, colore, cn.PT(7.5) * 0.22, "ms")
    return im.rotate(90, expand=True)


def fianco_destro():
    """Petrolio, con le sei competenze come adesivi in colonna."""
    im, d = pannello(PROFONDITA, ALTO)
    for i, sigla in enumerate(("MA", "DI", "CO", "OR", "CR", "RI")):
        incolla_centro(im, cn.adesivo(sigla, 10, (-6, 5, -3, 6, -5, 3)[i], 0.8),
                       P(PROFONDITA / 2 + (-4 if i % 2 else 4)), P(11 + i * 13.6))
    return im


def coperchio():
    """Rosa, col titolo: si legge dal davanti a scatola chiusa, quindi sul foglio è capovolto."""
    im, d = pannello(LARGO, PROFONDITA)
    f_t, righe, pt, _ = cn.adatta("COLLOCAMENTO", BAHN, 26, 14, P(LARGO - 10), 1, "Bold Condensed")
    scrivi(d, P(LARGO / 2), P(PROFONDITA / 2) + cn.PT(pt) * 0.36, righe[0], f_t, PETROLIO, 0, "ms")
    f_s = font(BAHN, 7, "SemiBold Condensed")
    scrivi(d, P(LARGO / 2), P(PROFONDITA / 2) + P(9.5), f"CDS · CARTE · {EDIZIONE}", f_s, PETROLIO, cn.PT(7) * 0.24, "ms")
    return im.rotate(180)


def fondo():
    im, d = pannello(LARGO, PROFONDITA)
    f_s = font(BAHN, 7, "SemiBold Condensed")
    scrivi(d, P(LARGO / 2), P(PROFONDITA / 2) - P(0.6), f"CDS · COLLOCAMENTO · PROTOTIPO {EDIZIONE} · 2026", f_s, PANNA,
           cn.PT(7) * 0.2, "ms")
    # la nota sulle immagini, spostata qui dal retro per dargli aria (10/11/2026)
    scrivi(d, P(LARGO / 2), P(PROFONDITA / 2) + P(4.2), "IMMAGINI GENERATE CON L'IA", font(BAHN, 6, "SemiBold Condensed"),
           ROSA, cn.PT(6) * 0.2, "ms")
    return im


def grafica(versione="A"):
    tela = Image.new("RGBA", (P(FOGLIO[0]), P(FOGLIO[1])), "white")
    d = ImageDraw.Draw(tela)
    a, b = yb0 - ALETTA, yb1 + ALETTA
    # prima le alette e le linguette con la loro abbondanza, poi i pannelli, poi di nuovo le alette
    # senza abbondanza: così l'abbondanza di un pannello non entra nell'aletta accanto, oltre il taglio
    # (l'aletta bassa del fianco rosa veniva per due millimetri petrolio come il fondo)
    campitura(d, xs1, a, xf, yb0, ROSA, "sda")
    campitura(d, xs1, yb1, xf, b, ROSA, "sdb")
    campitura(d, xs2, a, xe, yb0, PETROLIO, "sda")
    campitura(d, xs2, yb1, xe, b, PETROLIO, "sdb")
    campitura(d, xb, yt0, xs1, yt1, ROSA, "sda")          # linguetta del coperchio
    campitura(d, xf, ybb, xs2, ybt, PETROLIO, "sdb")      # linguetta del fondo
    campitura(d, xb, yt1, xs1, yb0, ROSA, "sd")           # coperchio
    campitura(d, xf, yb1, xs2, ybb, PETROLIO, "sd")       # fondo
    campitura(d, xb, yb0, xs1, yb1, PANNA, "b")           # retro
    campitura(d, xs1, yb0, xf, yb1, ROSA, "")             # fianco sinistro
    campitura(d, xf, yb0, xs2, yb1, PETROLIO, "a")        # fronte
    campitura(d, xs2, yb0, xe, yb1, PETROLIO, "d")        # fianco destro
    for x0, y0, x1, y1, colore in ((xs1, a, xf, yb0, ROSA), (xs1, yb1, xf, b, ROSA),
                                   (xs2, a, xe, yb0, PETROLIO), (xs2, yb1, xe, b, PETROLIO)):
        campitura(d, x0, y0, x1, y1, colore)
    tela.alpha_composite(retro(versione), (P(xb), P(yb0)))
    tela.alpha_composite(titolo_verticale(PROFONDITA, ALTO, ROSA, PETROLIO, "CDS · 2-4 PARTECIPANTI"), (P(xs1), P(yb0)))
    tela.alpha_composite(fronte(), (P(xf), P(yb0)))
    tela.alpha_composite(fianco_destro(), (P(xs2), P(yb0)))
    tela.alpha_composite(coperchio(), (P(xb), P(yt1)))
    tela.alpha_composite(fondo(), (P(xf), P(yb1)))
    return tela.convert("RGB")


def pdf(img, destino):
    doc = fitz.open()
    w, h = FOGLIO[0] * 72 / 25.4, FOGLIO[1] * 72 / 25.4
    pagina = doc.new_page(width=w, height=h)
    temp = STAMPA / "_scatola.jpg"
    img.save(temp, quality=92)
    xref = pagina.insert_image(pagina.rect, filename=str(temp))
    temp.unlink()
    # RGB semplice, senza profilo ICC: la stampante di Vittorio si è fermata su pagine meno semplici (10/11/2026)
    doc.xref_set_key(xref, "ColorSpace", "/DeviceRGB")
    k = 72 / 25.4
    # i marker di aira laser: riquadro bianco e quadretti neri pieni, senza tratto, nero solo (grigio 0)
    for (x, y, lw, lh), quadretti in segni_laser.marker(LAVORO):
        pagina.draw_rect(fitz.Rect(x * k, y * k, (x + lw) * k, (y + lh) * k), color=None, fill=(1,), width=0)
        for qx, qy, qw, qh in quadretti:
            pagina.draw_rect(fitz.Rect(qx * k, qy * k, (qx + qw) * k, (qy + qh) * k), color=None, fill=(0,), width=0)
    doc.set_metadata({"title": "Collocamento - scatola (A4 orizzontale, solo fronte, al 100%)"})
    doc.save(destino, garbage=3, deflate=True)


def anteprima(img, destino):
    """La grafica con le linee della fustella: rosso taglio, blu pieghe."""
    import re
    a = img.resize((img.width // 4, img.height // 4), Image.LANCZOS)
    d = ImageDraw.Draw(a)
    k = cn.PX / 4

    def arco(p0, r, grande, verso, p1, n=16):
        """I punti di un arco SVG di raggio r da p0 a p1 (solo cerchi, senza rotazione)."""
        (x0, y0), (x1, y1) = p0, p1
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = x1 - x0, y1 - y0
        corda = math.hypot(dx, dy)
        h = math.sqrt(max(r * r - corda * corda / 4, 0))
        segno = 1 if grande != verso else -1
        cx, cy = mx - segno * h * dy / corda, my + segno * h * dx / corda
        a0, a1 = math.atan2(y0 - cy, x0 - cx), math.atan2(y1 - cy, x1 - cx)
        da = a1 - a0
        if verso and da < 0:
            da += 2 * math.pi
        if not verso and da > 0:
            da -= 2 * math.pi
        return [(cx + r * math.cos(a0 + da * j / n), cy + r * math.sin(a0 + da * j / n)) for j in range(1, n + 1)]

    def punti(path):
        toks = re.findall(r"[MLAHVZ]|-?\d+(?:\.\d+)?", path)
        pts, i, cur = [], 0, None
        while i < len(toks):
            t = toks[i]
            if t in "ML":
                cur = (float(toks[i + 1]), float(toks[i + 2])); pts.append(cur); i += 3
            elif t == "A":
                fine = (float(toks[i + 6]), float(toks[i + 7]))
                pts += arco(cur, float(toks[i + 1]), int(float(toks[i + 4])), int(float(toks[i + 5])), fine)
                cur = fine; i += 8
            elif t == "H":
                cur = (float(toks[i + 1]), cur[1]); pts.append(cur); i += 2
            elif t == "V":
                cur = (cur[0], float(toks[i + 1])); pts.append(cur); i += 2
            else:
                i += 1
        return pts

    for colore, paths in (((0, 90, 255), pieghe()), ((255, 0, 0), tagli())):
        for path in paths:
            pts = [(x * k, y * k) for x, y in punti(path)]
            d.line(pts, fill=colore, width=2)
    a.save(destino)


if __name__ == "__main__":
    TAGLIO.mkdir(parents=True, exist_ok=True)
    (STAMPA / "collocamento_scatola.pdf").unlink(missing_ok=True)  # di prima delle due versioni
    for versione in ("A", "B"):
        img = grafica(versione)
        pdf(img, STAMPA / f"collocamento_scatola_{versione}.pdf")
        if versione == "A":
            anteprima(img, STAMPA / "collocamento_scatola_anteprima.png")
    (TAGLIO / "collocamento_scatola_taglio.svg").write_text(svg(), encoding="utf-8")
    print(f"scatola: interno {LARGO} x {ALTO} x {PROFONDITA} mm; fustella {larghezza_tot} x {altezza_tot} mm su A4, "
          f"margini {X0:.1f} e {Y0:.1f} mm")
    print("grafica/stampa/collocamento_scatola_A.pdf e _B.pdf, grafica/stampa/taglio/collocamento_scatola_taglio.svg")
