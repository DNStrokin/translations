# Glossario italiano

*The Italian glossary: agreed terms, writing rules, and open questions for everyone who translates Ferrite into Italian.*

Riferimento comune per chi traduce Ferrite in italiano. Il documento ha lo scopo di essere un posto centrale per le convenzioni adottate durante la traduzione.
Molti concetti sono presi dall'italiano tecnico standard.

## Regole

1. **Coerenza terminologica.** A ogni significato corrisponde un solo termine senza sinonimi.
2. **Forma delle istruzioni.** Imperativo in seconda persona: "Scegli A o B", non "Scegliere A o B". Se il soggetto è un oggetto, terza persona: "La manopola sceglie la zona".
3. **Forma di stati ed errori.** Impersonale: "scansione in corso", "passo fuori limiti".
4. **Lunghezza dei testi.** Lo schermo è largo 240 pixel: non superare la lunghezza dell'inglese se possibile. Una sola azione o informazione per frase.
5. **Uso degli articoli.** Solo nelle frasi, non nelle etichette e negli elenchi.
6. **Abbreviazioni ammesse.** RX, TX, freq, mic, msg, max, auto, sx, dx. Altre solo se il testo non ci sta.
7. **Maiuscole, punteggiatura e numeri.** Maiuscole e punteggiatura come nell'inglese. Decimali con il punto, come li mostra la radio: "8.33 kHz".
8. **Verifica del contesto.** La stessa parola inglese può avere significati ambigui che richiedono contesto fuori dalla matrice di traduzione tipo "range" qui sotto. Ogni testo riporta file e riga del codice (`#: src/...`) in [FerriteFW/ferrite](https://github.com/FerriteFW/ferrite) in modo da poter controllare con più contesto.

## Elementi invariati

Elementi che restano in inglese anche nel testo tradotto.

| Elemento | Esempi |
| --- | --- |
| Tasti | MENU, OK, BACK, EXIT, PTT, Push, BAND, SIDE1 |
| Percorsi di menu e codici | MENU 0 7 2, PIN-5, PWR-24.4 |
| Sigle | APRS, CTCSS, DCS, VFO, VOX, DTMF, SSID, AGC |
| Nomi che la radio mostra in inglese | Low Power Mode, HF mode, Hybrid mode, Watch, Pager, Smart, Dry TX, Extend TX |
| Comandi e campi del terminale | `slot A sql 4`, `step`, `mode`, `12.5kHz` |

## Terminologia

Termini adottati, con una nota dove il significato dipende dal contesto.

| Inglese | Italiano | Nota |
| --- | --- | --- |
| APRS path | path | |
| beacon | beacon | verbo: "inviare un beacon" |
| busy lockout | blocco canale occupato | |
| callsign | nominativo | |
| capitals | maiuscole | |
| carrier | portante | |
| channel | canale | |
| digipeater | digipeater | |
| end tone | roger beep | |
| grid, grid square | locatore | |
| hang time (VOX) | coda VOX | dentro il menu VOX: "Quanto resta in TX dopo che parli." |
| hold (un tasto) | tieni | "Tieni MENU" |
| keep (un valore) | salva, conferma | "tieni" è riservato a "hold" |
| keep (com'era) | lascia | "BACK lascia lo shift di prima" |
| keyed, key-up | in TX, al PTT | |
| knob | manopola | |
| mic gain | guadagno mic | |
| mode (nome di un campo) | modo | "modo o passo fuori limiti" |
| mode (in una frase) | modalità | "un'altra modalità usa il ricevitore" |
| offset (del ponte) | shift | |
| offset (dell'orologio) | scarto | |
| out of range | fuori limiti | valore non ammesso |
| pass (di un satellite) | passaggio | |
| priority channel | canale prioritario | |
| range (di frequenze) | intervallo | "Intervalli da scandire" |
| range (distanza) | raggio | "nessun canale nel raggio" |
| repeater | ponte | |
| resume (della scansione) | ripresa | |
| scan | scansione | |
| slot | slot | |
| split | split | |
| squelch | squelch | |
| stock firmware | firmware originale | |
| subtone | subtono | |
| tail | coda squelch | "coda" da sola può indicare quella del ponte |
| timeout | timeout | |
| up to, at most | max | "max 16 caratteri" |
| uplink, downlink | uplink, downlink | |
| waypoint | waypoint | invariato al plurale |
| zone | zona | |

## Termini da confermare

Termini per cui l'uso tra i radioamatori è diviso o i riscontri sono insufficienti. In assenza di una decisione si adotta la proposta.

| Inglese | Proposta | Alternative |
| --- | --- | --- |
| broadcast (radio FM) | broadcast | radiodiffusione |
| capcode | capcode | RIC |
| crossband | crossband | trasponder (si confonde con i satelliti) |
| custom | custom | personalizzato, dove c'è spazio |
| dialer (DTMF) | tastiera DTMF | combinatore, compositore |
| frequency counter | frequenzimetro | contatore |
| heard (elenco APRS) | ascoltate | ricevute |
| page (messaggio pager) | messaggio | chiamata |
| scope | scope | spettro |
| simplex | simplex | diretta |
| skip | salta, saltato | ignora, skip |
| step | passo | step |
| wide, narrow | wide, narrow | larga, stretta |

## Fonti

- Discussioni su [forumradioamatori.it](https://www.forumradioamatori.it/forum/)
- Traduzioni italiane di [CHIRP](https://github.com/kk7ds/chirp/blob/master/chirp/locale/it.po) e [OpenGD77](https://www.opengd77.com/downloads/localisation/onscreen_texts/italian.h)
- [Guida di stile di Mozilla Italia](https://mozilla-l10n.github.io/styleguides/it/), per l'uso dell'imperativo e della forma impersonale
