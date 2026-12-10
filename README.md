# SqueakID

Automatic detection, counting and classification of rat ultrasonic vocalizations (USVs). SqueakID is a free
program for Windows, Mac and Ubuntu that works offline. It counts 50-kHz and 22-kHz calls and sorts 50-kHz calls into eight subtypes.
The interface is in Spanish, English and Portuguese.

![SqueakID](website/figures/interface.png)

## Install

| Computer | Installer |
|---|---|
| Windows 10/11 | [SqueakID_instalador.exe](https://github.com/maRce10/SqueakID/releases/latest/download/SqueakID_instalador.exe) |
| Mac with Apple chip (M1 or later) | [SqueakID_mac_apple_silicon.dmg](https://github.com/maRce10/SqueakID/releases/latest/download/SqueakID_mac_apple_silicon.dmg) |
| Mac with Intel processor | [SqueakID_mac_intel.dmg](https://github.com/maRce10/SqueakID/releases/latest/download/SqueakID_mac_intel.dmg) |
| Ubuntu 22.04 or later | [SqueakID_ubuntu_amd64.deb](https://github.com/maRce10/SqueakID/releases/latest/download/SqueakID_ubuntu_amd64.deb) |

The installers are not digitally signed, so Windows and macOS show a warning the first time. The
[installation steps](https://marce10.github.io/SqueakID/#installation) explain how to continue.

Instrucciones completas en español: [usv_app/README.md](usv_app/README.md).

## Use from R

```r
remotes::install_github("maRce10/SqueakID", subdir = "usvtools")
usvtools::usv_install()          # Python environment
usvtools::usv_install_models()   # downloads the models
usvtools::usv_detect("recordings", "results", analysis = "classify50")
```

## Contents

| Folder | Content |
|---|---|
| `usv_app/` | desktop program (interface, installer scripts) and its manual in Spanish |
| `usvtools/` | R package, Shiny app, detection engine (`inst/python/usvdetect.py`) and models (`dist/modelos_usv/`) |
| `website/` | Quarto website: installation, manual, models, performance and running time |

GitHub Actions builds and tests the installers and publishes them as a release (`.github/workflows/build.yml`).
The texts in the three languages are in `usvtools/inst/python/translations.json`; `tests/check_translations.py` checks that none is missing.
Versions up to 0.5.0 were called "Analizar VUS".

Website: <https://marce10.github.io/SqueakID/>. This repository only has the software and the models it uses. The research
behind them (recordings, training and comparison of models) is in
[rat_vocalization_alcohol](https://github.com/maRce10/rat_vocalization_alcohol) and its [site](https://marce10.github.io/rat_vocalization_alcohol/).

Developed at the Centro de Investigación en Neurociencias, Universidad de Costa Rica.
