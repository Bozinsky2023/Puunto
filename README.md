# Puunto

**Italiano** · [English](README.en.md)

Quadrante digitale a matrice di punti per smartwatch con **Wear OS 4 o successivo**.

<p align="center"><img src="docs/preview.png" width="360" alt="Il quadrante Puunto con il tema Bianco"></p>

**[Scarica l'ultima versione](https://github.com/Bozinsky2023/Puunto/releases/latest)** · [Installazione](#installazione) · [Colori](#colori) · [Novità](CHANGELOG.md)

## Cosa mostra

- **Ora:** grande in 12 o 24 ore, a scelta; quella piccola mostra l'altro formato oppure un secondo fuso orario
- **Ghiera:** tacche delle ore con triangolo alle 12; le tacche sottili si colorano con il passare dei secondi
- **Data:** giorno della settimana, giorno e mese
- **Attività:** passi, km, kcal e battito cardiaco
- **Passi e batteria:** icone al centro, due barre a 10 punti che si riempiono verso l'esterno e le percentuali ai lati. Superato l'obiettivo passi, la percentuale continua oltre il 100%
- **Due widget** (complicazioni) in alto, da scegliere tra quelli del tuo orologio
- **Schermo sempre acceso:** versione ridotta con ora e data

<p align="center"><img src="docs/always-on.png" width="260" alt="Il quadrante con lo schermo sempre acceso"></p>

### Cosa si apre con un tocco

| Tocca | Si apre |
|---|---|
| Le quattro icone in basso | Telefono, messaggi, musica, impostazioni |
| La data | Calendario |
| BPM | Battito cardiaco |
| Il simbolo, la barra o la percentuale della batteria | Stato della batteria |
| Un widget | L'app a cui appartiene |

## Colori

Dieci combinazioni, da scegliere direttamente sull'orologio. Il colore delle tacche si sceglie a parte.

![Le dieci combinazioni di colore](docs/colori.png)

<details>
<summary>Dettaglio e codici dei colori</summary>

| Anteprima | Nome | Sfondo | Cifre e testo | Accento |
|---|---|---|---|---|
| <img src="docs/colori/01-mono.png" width="150" alt="Bianco"> | **Bianco** | `#000000` | `#F4F4F0` | `#F4F4F0` |
| <img src="docs/colori/02-coral.png" width="150" alt="Bianco / corallo"> | **Bianco / corallo** | `#000000` | `#F4F4F0` | `#FF6B4A` |
| <img src="docs/colori/03-amber.png" width="150" alt="Ambra"> | **Ambra** | `#000000` | `#FFB733` | `#FFE0A6` |
| <img src="docs/colori/04-aqua.png" width="150" alt="Acquamarina"> | **Acquamarina** | `#000000` | `#7FFFD4` | `#F4F4F0` |
| <img src="docs/colori/05-turquoise.png" width="150" alt="Turchese"> | **Turchese** | `#000000` | `#40E0D0` | `#FFC24A` |
| <img src="docs/colori/06-red.png" width="150" alt="Rosso notte"> | **Rosso notte** | `#000000` | `#FF5A4F` | `#FF9C94` |
| <img src="docs/colori/07-ice.png" width="150" alt="Ghiaccio"> | **Ghiaccio** | `#0B1524` | `#D6E8FF` | `#6FB4FF` |
| <img src="docs/colori/08-paper.png" width="150" alt="Chiaro"> | **Chiaro** | `#E6E8E1` | `#16181A` | `#C23A1C` |
| <img src="docs/colori/09-suunto.png" width="150" alt="Stile Suunto"> | **Stile Suunto** | `#000000` | `#FFFFFF` | `#147EAB` |
| <img src="docs/colori/10-olive.png" width="150" alt="Oliva chiarissimo"> | **Oliva chiarissimo** | `#000000` | `#F0F3DC` | `#E9EDB8` |

</details>

### Tacche e secondi

**Tacche principali** (ore e triangolo), **Tacche secondarie** e **Secondi** (il colore che avanza sulle tacche secondarie) si scelgono ognuno per conto suo: Originale, Bianco, Corallo, Ambra, Acquamarina, Turchese, Rosso notte, Ghiaccio, Nero (tema Chiaro), Stile Suunto, Oliva chiarissimo. "Originale" vale solo per le tacche. Per vedere avanzare i secondi scegli un colore diverso da quello delle tacche secondarie.

![Esempi di colori delle tacche, principali + secondarie + secondi](docs/tacche.png)

Le immagini sono generate dal file del quadrante con dati di esempio. Le icone dei widget possono cambiare da un orologio all'altro.

## Installazione

Ti servono un computer con [ADB](https://developer.android.com/tools/adb), e orologio e computer sulla stessa rete Wi-Fi.

1. Scarica `Puunto-1.0.15.apk` dalla [pagina delle release](https://github.com/Bozinsky2023/Puunto/releases/latest).
2. Sull'orologio apri le informazioni sul dispositivo nelle Impostazioni e tocca 7 volte il numero di build. Compaiono le **Opzioni sviluppatore**.
3. Nelle Opzioni sviluppatore attiva **Debug ADB** e **Debug wireless**, poi scegli l'associazione di un nuovo dispositivo.
4. Sul computer, con l'indirizzo e il codice mostrati dall'orologio:

   ```
   adb pair IP:PORTA_ASSOCIAZIONE
   adb connect IP:PORTA
   adb install -r Puunto-1.0.15.apk
   ```

5. Tieni premuto il quadrante attuale, scorri fino ad aggiungerne uno nuovo e scegli **Puunto**.

I nomi delle voci cambiano un po' da una marca all'altra. Finito, conviene disattivare il debug wireless.

**Personalizzare:** tieni premuto il quadrante e apri la personalizzazione per cambiare **Colori**, **Tacche principali**, **Tacche secondarie**, **Secondi**, **Formato 24 ore**, **Secondo fuso orario** e widget.

**Disinstallare:** `adb uninstall com.puunto.watchface`

## Domande frequenti

**Km e kcal sono precisi?** No, sono stime ricavate dai passi: 75 cm e 0,04 kcal a passo. Wear OS 4 non fornisce questi dati ai quadranti. Puoi cambiare i due valori in cima a `tools/gen_watchface.py` e ricompilare.

**Il battito mostra "--".** L'orologio non ha ancora una misura: indossalo e attendi qualche istante.

**Dopo un aggiornamento vedo ancora la versione vecchia.** Passa a un altro quadrante e poi torna su Puunto.

**Avevo già installato la 1.0.5, che si chiamava Punto.** Dalla 1.0.6 il quadrante si chiama Puunto e per l'orologio è un'app nuova. Installa Puunto, poi togli la vecchia con `adb uninstall com.puntowatch.watchface`. Colori e widget vanno scelti di nuovo.

**Un'icona non apre nulla.** Sull'orologio può mancare un'app per quella funzione.

**Come passo da 12 a 24 ore?** Nella personalizzazione del quadrante attiva **Formato 24 ore**. L'ora piccola passa al formato 12 ore con AM/PM.

<img src="docs/24-ore.png" width="260" alt="Il quadrante con l'ora grande in 24 ore">

**Come vedo l'ora di un altro Paese?** Nella personalizzazione scegli una città in **Secondo fuso orario**: l'ora piccola in alto passa a quella città, nello stesso formato dell'ora grande. Accanto compaiono la sigla della città e, sopra, AM, PM oppure 24h. L'ora legale si aggiorna da sola. Quando sei all'estero l'ora grande segue il posto in cui ti trovi, quindi scegli **Roma** per tenere d'occhio l'ora italiana.

<img src="docs/fuso-orario.png" width="260" alt="Il quadrante con l'ora di New York in alto">

Città disponibili: Roma, UTC, Anchorage, Atene, Auckland, Azzorre, Bangkok, Bogotà, Buenos Aires, Canarie, Caracas, Chicago, Città del Messico, Dacca, Delhi, Denver, Dubai, Giacarta, Hong Kong, Honolulu, Il Cairo, Istanbul, Johannesburg, Karachi, Lagos, Lisbona, Londra, Los Angeles, Maldive, Mauritius, Mosca, Nairobi, New York, Pechino, Perth, Reykjavik, San Paolo, Santiago, Seul, Singapore, Sydney, Tokyo. Per aggiungerne una basta una riga in `ZONES`, in `tools/gen_watchface.py`.

**I testi possono essere in un'altra lingua?** Non ancora: sono in italiano.

**Su quali orologi funziona?** È provato su un orologio con schermo rotondo da 466×466 pixel. Richiede Wear OS 4 (Android 13, API 33) o successivo.

## Privacy

Il quadrante è fatto di sole risorse in [Watch Face Format](https://developer.android.com/training/wearables/wff): non contiene codice, non chiede permessi, non raccoglie e non invia dati. Passi e battito li legge e li disegna il sistema.

## Per chi sviluppa

| Percorso | Contenuto |
|---|---|
| `app/src/main/res/raw/watchface.xml` | Il quadrante, generato dallo script |
| `tools/gen_watchface.py` | Disposizione, colori e testi: si modifica questo |
| `tools/build_assets.py` | Cifre, font e icone |
| `tools/render_preview.py` | Anteprima PNG a partire dall'XML |
| `tools/render_gallery.py` | Immagini della cartella `docs` |
| `tools/apkbuild.py`, `tools/apksign.py` | Compilazione e firma senza Android SDK |

**Con Android SDK 34:** `gradle :app:assembleRelease`

**Senza Android SDK** (Python 3 con `pillow`, `fonttools` e `cryptography`):

```
python3 tools/gen_watchface.py
python3 tools/render_preview.py app/src/main/res/drawable-nodpi/preview.png
python3 tools/apkbuild.py app/src/main build/unsigned.apk
PUUNTO_KEYSTORE_PASSWORD=... python3 tools/apksign.py sign build/unsigned.apk build/Puunto.apk tua-chiave.p12 alias
```

**Aggiungere un colore:** aggiungi una riga in fondo a `THEMES` in `tools/gen_watchface.py` (nome, sfondo, cifre, accento) e il nome inglese in `tools/render_gallery.py`.

**Attenzione al testo grande:** su un orologio reale un testo di dimensione 117 veniva rimpicciolito a circa un terzo. Per questo le cifre dell'ora sono immagini.

**Attenzione ai colori:** in ogni `ColorOption` servono almeno due valori, anche uguali. Con uno solo l'orologio ignora la scelta dell'utente, pur superando il validatore. `tools/check_bezel.py` controlla livelli e colori della ghiera.

**Pubblicare una release:** aumenta `versionCode` e `versionName` in `app/build.gradle.kts` e in `tools/apkbuild.py`, metti l'APK firmato in `release/Puunto-<versione>.apk`, aggiorna `release/NOTE.md` e fai push su `main`. GitHub crea tag e release. La chiave di firma non va mai caricata nel repository.

Segnalazioni e proposte sono benvenute nelle [Issues](https://github.com/Bozinsky2023/Puunto/issues): indica modello dell'orologio, versione di Wear OS e, se puoi, uno screenshot.

## Licenze

- Codice: [GPL-3.0](LICENSE)
- Cifre a punti e font "Puunto Matrix": originali di questo progetto, GPL-3.0
- Font "Puunto Text" e "Puunto AmPm": derivati da Barlow, [SIL OFL 1.1](FONT-LICENSE-OFL.txt)
- Icone: Material Symbols di Google, [Apache 2.0](assets/icons/LICENSE-Apache-2.0.txt)

"Suunto" è un marchio del rispettivo titolare. Il tema "Stile Suunto" ne richiama solo i colori: il progetto non è affiliato a Suunto né approvato da Suunto.
