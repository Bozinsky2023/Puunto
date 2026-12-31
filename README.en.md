# Puunto

[Italiano](README.md) · **English**

A dot-matrix digital watch face for smartwatches running **Wear OS 4 or later**.

<p align="center"><img src="docs/preview.png" width="360" alt="The Puunto watch face in the White theme"></p>

**[Download the latest version](https://github.com/Bozinsky2023/Puunto/releases/latest)** · [Installation](#installation) · [Colours](#colours) · [Changelog](CHANGELOG.md)

## What it shows

- **Time:** large clock in 12 or 24-hour format, as you prefer; the small one shows the other format or a second time zone
- **Bezel:** hour ticks with a triangle at 12; the thin ticks change colour as the seconds pass
- **Date:** weekday, day and month
- **Activity:** steps, km, kcal and heart rate
- **Steps and battery:** icons in the middle, two 10-dot bars that fill outwards, and percentages at the ends. Once the step goal is passed, the percentage keeps going beyond 100%
- **Two widgets** (complications) at the top, chosen from those on your watch
- **Always-on display:** a reduced version with time and date

<p align="center"><img src="docs/always-on.png" width="260" alt="The watch face on the always-on display"></p>

The labels on the watch are in Italian: PASSI means steps, and the weekday and month names are Italian too.

### What a tap opens

| Tap | Opens |
|---|---|
| The four icons at the bottom | Phone, messages, music, settings |
| The date | Calendar |
| BPM | Heart rate |
| The battery icon, bar or percentage | Battery status |
| A widget | The app it belongs to |

## Colours

Ten combinations, selectable on the watch itself. Tick colours are chosen separately.

![The ten colour combinations](docs/colori.png)

<details>
<summary>Close-ups and colour codes</summary>

| Preview | Name on the watch | Background | Digits and text | Accent |
|---|---|---|---|---|
| <img src="docs/colori/01-mono.png" width="150" alt="White"> | **Bianco**<br>White | `#000000` | `#F4F4F0` | `#F4F4F0` |
| <img src="docs/colori/02-coral.png" width="150" alt="White / coral"> | **Bianco / corallo**<br>White / coral | `#000000` | `#F4F4F0` | `#FF6B4A` |
| <img src="docs/colori/03-amber.png" width="150" alt="Amber"> | **Ambra**<br>Amber | `#000000` | `#FFB733` | `#FFE0A6` |
| <img src="docs/colori/04-aqua.png" width="150" alt="Aquamarine"> | **Acquamarina**<br>Aquamarine | `#000000` | `#7FFFD4` | `#F4F4F0` |
| <img src="docs/colori/05-turquoise.png" width="150" alt="Turquoise"> | **Turchese**<br>Turquoise | `#000000` | `#40E0D0` | `#FFC24A` |
| <img src="docs/colori/06-red.png" width="150" alt="Night red"> | **Rosso notte**<br>Night red | `#000000` | `#FF5A4F` | `#FF9C94` |
| <img src="docs/colori/07-ice.png" width="150" alt="Ice"> | **Ghiaccio**<br>Ice | `#0B1524` | `#D6E8FF` | `#6FB4FF` |
| <img src="docs/colori/08-paper.png" width="150" alt="Light"> | **Chiaro**<br>Light | `#E6E8E1` | `#16181A` | `#C23A1C` |
| <img src="docs/colori/09-suunto.png" width="150" alt="Suunto style"> | **Stile Suunto**<br>Suunto style | `#000000` | `#FFFFFF` | `#147EAB` |
| <img src="docs/colori/10-olive.png" width="150" alt="Palest olive"> | **Oliva chiarissimo**<br>Palest olive | `#000000` | `#F0F3DC` | `#E9EDB8` |

</details>

### Ticks and seconds

**Tacche principali** (hours and triangle), **Tacche secondarie** (thin ticks) and **Secondi** (the colour that advances over the thin ticks) are each chosen on their own: Original (*Originale*), White (*Bianco*), Coral (*Corallo*), Amber (*Ambra*), Aquamarine (*Acquamarina*), Turquoise (*Turchese*), Night red (*Rosso notte*), Ice (*Ghiaccio*), Black, for the Light theme (*Nero (tema Chiaro)*), Suunto style (*Stile Suunto*), Palest olive (*Oliva chiarissimo*). "Original" applies to ticks only. To see the seconds advance, pick a colour different from the thin ticks.

![Examples of tick colours, hour ticks + thin ticks + seconds](docs/tacche.png)

The pictures are generated from the watch face file with sample data. Widget icons may differ from one watch to another.

## Installation

You need a computer with [ADB](https://developer.android.com/tools/adb), and the watch and computer on the same Wi-Fi network.

1. Download `Puunto-1.0.15.apk` from the [releases page](https://github.com/Bozinsky2023/Puunto/releases/latest).
2. On the watch, open the device information in Settings and tap the build number 7 times. **Developer options** appears.
3. In Developer options turn on **ADB debugging** and **Wireless debugging**, then choose to pair a new device.
4. On the computer, using the address and code shown on the watch:

   ```
   adb pair IP:PAIRING_PORT
   adb connect IP:PORT
   adb install -r Puunto-1.0.15.apk
   ```

5. Press and hold the current watch face, scroll until you can add a new one, and pick **Puunto**.

Menu names vary slightly between brands. It is a good idea to turn wireless debugging off when you are done.

**Customise:** press and hold the watch face and open its settings to change **Colori** (colours), **Tacche principali** (hour ticks), **Tacche secondarie** (thin ticks), **Secondi** (seconds), **Formato 24 ore** (24-hour format), **Secondo fuso orario** (second time zone) and the widgets.

**Uninstall:** `adb uninstall com.puunto.watchface`

## FAQ

**Are km and kcal accurate?** No, they are estimates based on steps: 75 cm and 0.04 kcal per step. Wear OS 4 does not provide this data to watch faces. You can change both values at the top of `tools/gen_watchface.py` and rebuild.

**Heart rate shows "--".** The watch has no reading yet: put it on and wait a moment.

**I still see the old version after an update.** Switch to another watch face, then back to Puunto.

**I already installed 1.0.5, which was called Punto.** From 1.0.6 the watch face is called Puunto, and the watch treats it as a new app. Install Puunto, then remove the old one with `adb uninstall com.puntowatch.watchface`. Colours and widgets need to be chosen again.

**An icon does nothing.** Your watch may not have an app for that function.

**How do I switch between 12 and 24-hour time?** Turn on **Formato 24 ore** in the watch face settings. The small clock then switches to 12-hour time with AM/PM.

<img src="docs/24-ore.png" width="260" alt="The watch face with the large clock in 24-hour format">

**How do I see the time in another country?** Pick a city under **Secondo fuso orario** in the watch face settings: the small clock at the top switches to that city, in the same format as the large clock. Beside it are the city code and, above that, AM, PM or 24h. Daylight saving time is handled automatically. When you travel, the large clock follows your location, so pick your home city to keep an eye on the time there.

<img src="docs/fuso-orario.png" width="260" alt="The watch face with New York time at the top">

Available cities, with the Italian name shown on the watch where it differs: Rome (*Roma*), UTC, Anchorage, Athens (*Atene*), Auckland, Azores (*Azzorre*), Bangkok, Bogota (*Bogotà*), Buenos Aires, Canary Islands (*Canarie*), Caracas, Chicago, Mexico City (*Città del Messico*), Dhaka (*Dacca*), Delhi, Denver, Dubai, Jakarta (*Giacarta*), Hong Kong, Honolulu, Cairo (*Il Cairo*), Istanbul, Johannesburg, Karachi, Lagos, Lisbon (*Lisbona*), London (*Londra*), Los Angeles, Maldives (*Maldive*), Mauritius, Moscow (*Mosca*), Nairobi, New York, Beijing (*Pechino*), Perth, Reykjavik, Sao Paulo (*San Paolo*), Santiago, Seoul (*Seul*), Singapore, Sydney, Tokyo. Adding one takes a single line in `ZONES`, in `tools/gen_watchface.py`.

**Can the labels be in another language?** Not yet: they are in Italian.

**Which watches does it work on?** It has been tested on a watch with a round 466×466 pixel display. It requires Wear OS 4 (Android 13, API 33) or later.

## Privacy

The watch face consists only of resources in [Watch Face Format](https://developer.android.com/training/wearables/wff): it contains no code, requests no permissions, and neither collects nor sends data. Steps and heart rate are read and drawn by the system.

## For developers

| Path | Contents |
|---|---|
| `app/src/main/res/raw/watchface.xml` | The watch face, generated by the script |
| `tools/gen_watchface.py` | Layout, colours and text: edit this one |
| `tools/build_assets.py` | Digits, fonts and icons |
| `tools/render_preview.py` | PNG preview drawn from the XML |
| `tools/render_gallery.py` | Images in the `docs` folder |
| `tools/apkbuild.py`, `tools/apksign.py` | Build and signing without the Android SDK |

**With Android SDK 34:** `gradle :app:assembleRelease`

**Without the Android SDK** (Python 3 with `pillow`, `fonttools` and `cryptography`):

```
python3 tools/gen_watchface.py
python3 tools/render_preview.py app/src/main/res/drawable-nodpi/preview.png
python3 tools/apkbuild.py app/src/main build/unsigned.apk
PUUNTO_KEYSTORE_PASSWORD=... python3 tools/apksign.py sign build/unsigned.apk build/Puunto.apk your-key.p12 alias
```

**Adding a colour:** append a line to `THEMES` in `tools/gen_watchface.py` (name, background, digits, accent) and its English name in `tools/render_gallery.py`.

**Beware of large text:** on a real watch, text at size 117 was shrunk to about a third. That is why the clock digits are images.

**Beware of colours:** every `ColorOption` needs at least two values, even identical ones. With a single value the watch ignores the user's choice, although the validator accepts it. `tools/check_bezel.py` checks the bezel layers and colours.

**Publishing a release:** raise `versionCode` and `versionName` in `app/build.gradle.kts` and `tools/apkbuild.py`, put the signed APK in `release/Puunto-<version>.apk`, update `release/NOTE.md` and push to `main`. GitHub creates the tag and the release. Never commit the signing key.

Reports and suggestions are welcome in [Issues](https://github.com/Bozinsky2023/Puunto/issues): please include the watch model, Wear OS version and, if possible, a screenshot.

## Licences

- Code: [GPL-3.0](LICENSE)
- Dot digits and "Puunto Matrix" font: original to this project, GPL-3.0
- "Puunto Text" and "Puunto AmPm" fonts: derived from Barlow, [SIL OFL 1.1](FONT-LICENSE-OFL.txt)
- Icons: Google Material Symbols, [Apache 2.0](assets/icons/LICENSE-Apache-2.0.txt)

"Suunto" is a trademark of its owner. The "Stile Suunto" theme only echoes its colours: this project is not affiliated with or endorsed by Suunto.
