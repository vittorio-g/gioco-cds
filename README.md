# Collocamento

Gioco di carte competitivo: formi dei lavoratori e li mandi a lavorare. Due mazzi da 60 carte, lavoratori e ambiti, con sei simboli.

- **Tavolo online per provarlo:** <https://collocamento.cortivo81.workers.dev>
- **Salvataggio per Tabletop Simulator:** [tts/Collocamento.json](tts/Collocamento.json)
- **Regole:** [REGOLAMENTO.md](REGOLAMENTO.md)
- **Problemi aperti e cose da guardare nei playtest:** [BUCHI.md](BUCHI.md)
- **Cambiamenti dopo la stampa del 28 ottobre**, compreso il playtest di novembre: [PROSSIMA_VERSIONE.md](PROSSIMA_VERSIONE.md)
- **Variante Carte**, il prototipo di carte in tempo reale: [regole](variante-carte/REGOLAMENTO.md)
- **Mercato del Lavoro**, il prototipo di destrezza in tempo reale: [regole](mercato-del-lavoro/REGOLAMENTO.md) e [simulazioni](mercato-del-lavoro/BUCHI.md)
- **Il documento per il pitch**, con i tre regolamenti rivisti: [che cosa è stato rivisto](pitch/REVISIONI.md); il PDF è su Drive

## Cosa c'è nel repository

| Cartella | Contenuto |
|---|---|
| `mazzi/` | Gli elenchi delle carte in uso, a sei simboli: `lavoratori.csv` (60) e `ambiti.csv` (30 ambiti in 5 categorie; nel mazzo ce ne sono due copie di ognuno, 60 carte). In `dieci_simboli/` ci sono le terne stampate sui PDF originali: servono per confronto nelle simulazioni. |
| `webapp/` | Il tavolo online: un Worker di Cloudflare con un Durable Object per stanza. Non applica regole: le carte si muovono liberamente. |
| `webapp/public/carte/` | Le carte nella versione leggera che il tavolo mostra. |
| `webapp/public/tts/` | I fogli di carte che Tabletop Simulator scarica dal tavolo online. |
| `tts/` | Il salvataggio per Tabletop Simulator. |
| `strumenti/` | Simulazioni tra bot e prove automatiche del tavolo. |
| `variante-carte/` | Il prototipo di carte in tempo reale: le regole dei designer. |
| `mercato-del-lavoro/` | Il prototipo di destrezza: le regole dei designer, un modello della partita e i risultati. |
| `playtest/` | Il riepilogo del playtest di novembre 2026 per gli altri designer: sorgente LaTeX e script delle figure; il PDF è su Drive. |
| `pitch/` | Il documento per il pitch: i tre regolamenti (Collocamento, Variante Carte, Mercato del Lavoro) rivisti e impaginati nello stile delle carte. Sorgente LaTeX, script delle figure ed elenco delle revisioni. |
| `grafica/` | `da_pdf.py`, che dai PDF della grafica ricava tutte le immagini, e i dati delle carte (`dati/`, con i nomi dei poteri in `poteri.json`). `carte_nuove.py` disegna le carte nuove (stile scelto: B), `pnp.py` fa il print and play; `poteri.py` decide quale Persona ha quale potere. In `stampa/` i sorgenti dei PDF da stampare e, in `stampa/taglio/`, i profili per il laser. Gli altri script sono quelli della prima grafica. |
| `carte/` | Il PDF del primo mazzo a due facce, superato. |

## Le immagini che non stanno qui

Le immagini pesanti della grafica sono su Google Drive, non su GitHub:

**<https://drive.google.com/drive/folders/1UkiaF48R0Z50-YaqFt-eZ8gDOUbSMj-E>**

| Cartella su Drive | Contenuto |
|---|---|
| `pdf/` | I due PDF originali della grafica, con le terne a 10 simboli: `lavoratori_A4.pdf` e `ambiti_A4.pdf`. Da qui si rifà tutto. |
| `carte_v2/` | Le carte dei designer, a sei simboli, una per file in PNG: `lavoratori/` (60 più il dorso) e `ambiti/` (30 più il dorso). Da qui vengono i disegni degli Ambiti delle carte nuove. |
| `carte_v3/` | Le carte nuove del print and play (stile B, con l'abbondanza): `persone/` (60), `ambiti/` (30), `eventi/` (12) e le due facce della carta riassunto. Si rifanno con `py -3 grafica/carte_nuove.py B`. |
| `stampa/` | I PDF da stampare, con le carte in uso: nove per pagina, fronte e retro, con i segni di taglio. |
| `stampa/collocamento_pnp_A_con_eventi.pdf`, `stampa/collocamento_pnp_B_senza_eventi.pdf` | Il print and play di Collocamento nelle due versioni del playtest a confronto, ognuna in un file solo da stampare fronte e retro in una volta: 60 Persone col potere, 60 Ambiti, carte riassunto e (nella A) 12 eventi pronti per il taglio laser, il regolamento in libretto formato carta e la scatola. |
| `pitch/` | Il documento per il pitch, `regolamenti.pdf`, il regolamento di Collocamento in libretto formato carta (`regolamento_carta.html` → `regolamento_carta_A.pdf`, `_B.pdf`), il libretto A5 (`regolamento_a5.html`) e le immagini che servono (`img/`). |
| `illustrazioni/` | Le illustrazioni originali della prima grafica: 60 lavoratori e 24 ambiti. |
| `carte/` | Le carte della prima grafica. |
| `prove_stile/` | Le prove dei quattro stili fatte prima di scegliere. |

La cartella è privata: si apre con l'account Google di Vittorio.

## Ripartire da un altro computer

**Il computer da tenere sempre pronto è il PC di Ema (`PC_vecchio_ema`)**: l'ha stabilito Vittorio il 15 dicembre 2026. Lì deve esserci tutto quello che serve per rifare grafica, print and play, regolamenti e tavolo online, così si riparte senza installare niente:

- Git, con il progetto clonato e aggiornato;
- Node 22 o successivo;
- Python 3 con PyMuPDF, Pillow e NumPy (`py -3 -m pip install pymupdf pillow numpy`);
- pdflatex con TikZ (per i PDF da stampare);
- Microsoft Edge, che stampa i regolamenti col carattere Bahnschrift di Windows;
- Wrangler (`npm install -g wrangler`), collegato all'account Cloudflare del Worker `collocamento`;
- le immagini da Drive (vedi sopra) al loro posto: `grafica/pdf/`, `grafica/illustrazioni/`, `grafica/carte_v2/`, `grafica/dorsi_proposte/`.

Quando il progetto comincia a usare uno strumento nuovo, va installato anche lì. Su qualunque altro computer servono le stesse cose, con questi passi:

1. **Scaricare il progetto.**
   ```bash
   git clone https://github.com/vittorio-g/gioco-cds
   ```
2. **Recuperare le immagini.** Scaricare da Drive le cartelle `pdf`, `illustrazioni`, `carte_v2` e `dorsi_proposte` e metterle dentro `grafica/`. Servono solo per rifare la grafica, il print and play e i regolamenti: il tavolo funziona già con quello che c'è nel repository.
3. **Collegare Cloudflare.** `wrangler login`, con l'account che ospita il Worker `collocamento`.

I comandi qui sotto si danno dalla cartella del progetto.

### Tavolo online

```bash
wrangler dev --config webapp/wrangler.jsonc --port 8791
```

Si apre su <http://localhost:8791>. Per pubblicare: `wrangler deploy --config webapp/wrangler.jsonc`.

### Tabletop Simulator

`tts/Collocamento.json` è un tavolo salvato con i due mazzi coperti e le mani dei giocatori. Si copia in `Documenti/My Games/Tabletop Simulator/Saves/` e si apre dal gioco con *Games → Save & Load*. Le immagini delle carte le scarica dal tavolo online (`/tts/...`), quindi funziona anche per chi si collega alla partita. I mazzi sono in ordine di numero: vanno mescolati.

### Prove automatiche

```bash
node strumenti/prova_stanza.mjs http://localhost:8791
```

Fa sedere tre giocatori finti e controlla le azioni del tavolo. Le prove nel browser, con mouse e tocchi veri, chiedono un passo in più:

```bash
npm install --prefix strumenti
```

Poi si avvia Edge a parte, in un altro terminale, e si lanciano le due prove:

```bash
"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless --disable-gpu --remote-debugging-port=9333 --user-data-dir=<cartella vuota> about:blank
```

```bash
node strumenti/prova_computer.mjs http://localhost:8791
node strumenti/prova_telefono.mjs http://localhost:8791
```

C'è anche una prova con WebKit, il motore di Safari, in formato iPhone. Non sostituisce un iPhone vero, ma trova gli errori che dipendono dal motore:

```bash
npx --prefix strumenti playwright-core install webkit
node strumenti/prova_iphone.mjs http://localhost:8791
```

Tutte accettano anche l'indirizzo del tavolo online. Subito dopo una pubblicazione la stanza si riavvia e una prova può fallire: basta rilanciarla.

### Simulazioni

```bash
node strumenti/analisi.mjs
```

Partite tra bot con le regole di [REGOLAMENTO.md](REGOLAMENTO.md), scritte in `strumenti/regole.mjs`. I numeri di [BUCHI.md](BUCHI.md) vengono da qui. Le varianti da provare (formazioni negli scarti, una copia sola degli ambiti, ricambio del mercato, chi ha quale potere) ci sono come opzioni. Tutto insieme ci mette qualche minuto; `node strumenti/analisi.mjs valore bilancia` lancia solo alcune parti. Le parti sugli stili di gioco sono `stili`, `risposta`, `selettivi`, `adattivi` e `regole`.

### Simulazioni di Mercato del Lavoro

```bash
node mercato-del-lavoro/analisi.mjs
```

Un modello della partita del prototipo di destrezza ([regole](mercato-del-lavoro/REGOLAMENTO.md)), scritto in `mercato-del-lavoro/modello.mjs`. La fisica (quanto spesso cade qualcosa, quanto è grande la pedana) è fatta di ipotesi dichiarate in cima al file; [mercato-del-lavoro/BUCHI.md](mercato-del-lavoro/BUCHI.md) dice quali conclusioni reggono quando cambiano. Tutto insieme ci mette una decina di minuti; `node mercato-del-lavoro/analisi.mjs conti base` lancia solo alcune parti.

### Print and play di Collocamento

```bash
py -3 grafica/pnp.py
```

Scrive le due versioni del playtest a confronto (novembre 2026), da stampare ognuna in una volta, fronte e retro sul lato lungo, al 100%: `grafica/stampa/collocamento_pnp_A_con_eventi.pdf` (20 fogli) e `collocamento_pnp_B_senza_eventi.pdf` (19 fogli), ognuno con la scatola in fondo. `py -3 grafica/pnp.py B` ne fa una sola. Persone e Ambiti sono uguali; cambiano il regolamento, le carte riassunto e i fogli degli eventi, e i pezzi che cambiano dicono la versione.

| Fogli | Contenuto |
|---|---|
| 1-7 | Le 60 Persone, col potere scritto sulla carta, dorsi rosa |
| 8-14 | I 60 Ambiti (due copie dei 30), dorsi petrolio |
| 15 (A) | Le carte evento 1-9, dorsi panna |
| 16 (A) | 4 carte riassunto (il turno; punti e poteri), stampate sui due lati, e le carte evento 10-12; gli ultimi due posti restano vuoti |
| 15 (B) | Le 4 carte riassunto della versione B, negli stessi posti; il resto del foglio è bianco |
| poi 3 | Il regolamento della versione, già imposto: un libretto formato carta di 36 pagine, nove fogli da 88 x 126 da tagliare (lavoro 12 del laser), piegare a metà e pinzare |
| ultimo | La scatola della versione, A4 orizzontale, solo fronte (il retro è bianco): non si plastifica, si incolla su due cartoncini e si taglia al laser |

Lo script scrive anche `grafica/stampa/collocamento_regolamento_a4_A.pdf` e `_B.pdf`, solo i tre fogli del regolamento, da stampare a parte con le stesse impostazioni, e `collocamento_pnp_A_dopo_gli_ambiti.pdf` e `_B_`, il print and play dal foglio 15 alla scatola, da ristampare da solo se la stampante si ferma dopo gli Ambiti. Il regolamento è un libretto grande come una carta (63 x 88 mm, 36 pagine dal 15 dicembre 2026: il regolamento riscritto dopo il playtest, con le parole del gioco definite dove compaiono la prima volta e gli esempi dei controlli fatti con le carte vere), così sta nella scatola sopra le carte: su ogni facciata quattro coppie di pagine con i crocini, e sul fronte i marker del lavoro 12 del laser (marker 36-38, assegnato da LASER l'11 novembre 2026; taglio in `grafica/stampa/taglio/collocamento_libretto_taglio.svg`, quattro posti da 88 x 126 ad angoli vivi, la piega a mano); tagliate, piegate a metà, infilate una nell'altra e pinzate nel dorso fanno il libretto. Non si plastifica. Se le pagine non sono un multiplo di 4, `libretto.py` aggiunge pagine per gli appunti prima del retro. Il sorgente è `pitch/regolamento_carta.html`: i pezzi di una sola versione stanno fra i commenti `A` e `/A` o `B` e `/B`, e `pitch/libretto.py` ne stampa le due versioni (con `a5` stampa il libretto A5 di 16 pagine, `pitch/regolamento_a5.html`, che resta per consultarlo: ripete le parole del libretto formato carta, che è la fonte delle regole, e `pnp.py` lo rifà ogni volta in `grafica/stampa/collocamento_regolamento_a5_A.pdf` e `_B.pdf`).

Carte e riassunti hanno un solo colore di fondo fino al bordo e 2 mm di abbondanza per lato su tutte e due le facciate: uno scarto del taglio non si vede. Testi e simboli stanno ad almeno 3 mm dal taglio. Sul fronte di ogni foglio di carte ci sono tre marker ArUco da 5 mm, con cui il laser di aira trova il foglio con la telecamera (dal 5 novembre 2026, al posto dei crocini): le pagine coi marker vengono da `laser-designs` (`designs/fogli-stampati/segni`) e sono copiate in `grafica/stampa/segni/`, lavoro 4 per i fogli da 9 carte, lavoro 5 per quello da 7 e lavoro 12 per i fogli del libretto. I profili di taglio sono in `grafica/stampa/taglio/` (SVG, solo il gruppo CUT): la sessione LASER li copia in `laser-designs` come lavori 4, 5 e 12. Senza laser si taglia a mano: lo spazio di 4 mm tra le carte basta per la taglierina.

Le carte sono quelle di `grafica/carte_nuove.py` nello stile B, scelto da Vittorio il 28 ottobre 2026: titolo stretto e grande in Bahnschrift, Persone su bianco panna, Ambiti su petrolio, icone come adesivi in fila in alto a sinistra, sempre nell'ordine Manualità, Digitale, Comunicazione, Organizzazione, Creatività, Ricerca (dal playtest di novembre 2026: in colonna sul lato destro le copriva il ventaglio). Le carte evento hanno il fondo rosa e solo testo; i loro dati sono in `grafica/dati/eventi.json`. Se `grafica/carte_v3/` manca, `pnp.py` la rifà. Le illustrazioni delle Persone vengono dagli originali (`grafica/illustrazioni/lav`) e il ritaglio tiene dentro la testa: i riquadri dei volti sono in `grafica/dati/volti.json`, e lo script si ferma se un ritaglio ne taglia uno. Le icone in alta risoluzione (`grafica/dati/icone_hd/`) le fa `grafica/icone_hd.py`. Lo stesso script, con `proposte`, rifà le tre proposte di design (A Fanzine, B Manifesto, C Schedario).

I dorsi sono quelli della proposta B di `grafica/dorsi_proposte/` (generati da `grafica/genera_dorsi.mjs`, su Drive); sul dorso delle Persone la fascia dice PERSONE (`grafica/dorso_persone.py`), il dorso degli Ambiti sono i **Timbri** (scelti da Vittorio il 10 novembre 2026): la stessa fascia centrale di Persone ed Eventi e le sei icone come timbri d'ufficio, nell'ordine delle carte. Li ha generati `grafica/genera_dorsi_ambiti.mjs` (proposta `grafica_timbri`) insieme alle altre proposte (`grafica/dorsi_proposte/ambiti_*.png`, su Drive). Il dorso degli eventi è un collage di giornali su fondo panna, generato da `grafica/genera_dorso_eventi.mjs` (`grafica/dorsi_proposte/eventi.png`, su Drive); se manca, `pnp.py` usa la prima pagina di giornale disegnata da `grafica/dorso_eventi.py`. Il regolamento è `pitch/regolamento_carta.html`, nello stile delle carte: `pitch/libretto.py` lo stampa in PDF con Microsoft Edge (carattere Bahnschrift, di Windows), e `pnp.py` lo rifà ogni volta. Il fondo arriva al bordo della pagina, ma testi e figure stanno ad almeno 6 mm, per le stampanti che non arrivano al margine; anche marker e intestazioni dei fogli di carte stanno ad almeno 4,5 mm dal bordo. Servono da Drive `grafica/illustrazioni/`, `grafica/carte_v2/` e `pitch/img/` (o `py -3 pitch/figure.py`).

Le proposte di logo (A il timbro, B l'incastro, C la coppia di carte) le genera `grafica/genera_logo.mjs` in `grafica/logo_proposte/`, fuori da git e su Drive; la chiave si legge da `OPENAI_API_KEY`. Il 30 ottobre 2026 Vittorio ha preferito il timbro tondo (A2); la versione con dei simboli al posto delle stelline è `A2_categorie`, una modifica di A2 (`MODIFICHE` nello script). Vittorio ha tenuto la scritta così; i simboli li sostituisce `py -3 grafica/logo_simboli.py`: dal 10 novembre 2026, tolte le categorie dal gioco, sono le sei icone delle competenze nell'ordine delle carte, come riquadri timbrati col disegno scavato, a passo costante sull'arco. Scrive `A2_competenze.png`.

I nomi dei poteri stanno in `grafica/dati/poteri.json`; quale Persona ha quale potere lo calcola `grafica/poteri.py`, col potere più utile alle Persone più difficili da formare. Li leggono sia `pnp.py` sia `pitch/figure.py`, che scrive `pitch/poteri.tex` per i documenti LaTeX.

### Scatola di Collocamento

```bash
py -3 grafica/scatola.py
```

Scrive `grafica/stampa/collocamento_scatola.pdf`: una scatola a ribalta classica da mazzo di carte, su un A4 orizzontale da stampare su cartoncino, solo fronte, al 100%. Interno 65 x 90 x 40 mm, per le 124 carte e i 4 token plastificati (carta normale da 100-120 g in buste da 2 x 75 micron, 0,25-0,30 mm a carta); il regolamento non ci va. Linguette di chiusura tonde a tutta larghezza, alette con gli angoli tondi. Nello stile delle carte: fronte petrolio come la copertina del regolamento, retro panna con il contenuto e in fondo il logo del CdS (`grafica/dati/logo_cds.svg`, ricolorato in petrolio) e quello di Intesa Sanpaolo per il contributo del Fondo di beneficenza (`grafica/dati/logo_intesa_sanpaolo.svg`, nei suoi colori), un fianco rosa e uno petrolio. Il profilo di taglio (`grafica/stampa/taglio/collocamento_scatola_taglio.svg`: taglio, pieghe da cordonare e crocini) e il progetto LightBurn sono nella repo `laser-designs`, cartella `designs/collocamento-scatola`. Le misure stanno in cima allo script: se il mazzo viene più spesso si cambia `PROFONDITA`.

### Documento per il pitch

```bash
py -3 pitch/figure.py
```

prepara in `pitch/img/` le immagini che il documento usa, partendo da `grafica/carte_v3/` (le carte nuove), `grafica/carte_v2/` e `grafica/illustrazioni/` (da Drive), e scrive `pitch/poteri.tex` coi nomi dei poteri. In alternativa si scarica da Drive la cartella `pitch/img`. Poi, da dentro `pitch/`, `pdflatex regolamenti.tex` (il documento del pitch); il libretto di Collocamento si fa con `py -3 pitch/libretto.py`. Serve una distribuzione LaTeX con TikZ, tcolorbox, TeX Gyre Heros e qrcode.

### Grafica

Le carte si ricavano da due PDF con nove carte per pagina, e dai due elenchi in `mazzi/`. Un comando solo fa tutto il resto:

```bash
py -3 -m pip install pymupdf pillow
py -3 grafica/da_pdf.py
```

Legge `grafica/pdf/lavoratori_A4.pdf` e `grafica/pdf/ambiti_A4.pdf` e scrive:

- `grafica/carte_v2/` — le carte a piena misura, una per file;
- `grafica/stampa/` — i PDF da stampare, fatti con pdflatex;
- `webapp/public/carte/` — le carte leggere per il tavolo, la legenda e `indice.json`, con nomi e battute presi da `grafica/dati/`;
- `webapp/public/icone/` — le icone, ritagliate dalle carte;
- `webapp/public/tts/` e `tts/Collocamento.json` — fogli e salvataggio per Tabletop Simulator.

**Le icone di ogni carta le decidono i mazzi, non i PDF.** I PDF portano ancora le terne a 10 simboli: dove `mazzi/lavoratori.csv` o `mazzi/ambiti.csv` vogliono un'icona diversa, lo script la ridisegna copiando icona e sigla da una carta che ha già quel simbolo. Per cambiare le icone di una carta basta correggere il CSV e rilanciare. Poi si pubblica il tavolo, perché Tabletop Simulator scarica i fogli da lì.

In `grafica/dati/` ci sono anche la legenda dei simboli (`legenda.png`) e il dorso dei lavoratori (`dorso_lavoratori.png`), che dice quante sono le attitudini: se cambiano i simboli vanno rifatti.

Se nei PDF cambiano nomi o battute, vanno corretti a mano in `grafica/dati/lavoratori.json` e `grafica/dati/ambiti_v4.json`: nei PDF il testo è disegnato, lo script non lo legge.

Gli altri script di `grafica/` (`genera.mjs`, `carte.mjs`, `esporta.py`, `icone.mjs`, `tavola.py`) sono quelli della prima grafica: generano le illustrazioni e montano le carte nel vecchio formato.

## Cosa non è nel repository

- La chiave di OpenAI e l'accesso a Cloudflare: vanno impostati su ogni computer.
- Le stanze aperte e il loro stato: stanno su Cloudflare.
- Le immagini pesanti della grafica: stanno su Drive, come spiegato sopra.
