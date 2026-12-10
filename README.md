# SqueakID

Automatic detection, counting and classification of rat ultrasonic vocalizations (USVs). SqueakID is a free Windows
program that works offline. It counts 50-kHz and 22-kHz calls and sorts 50-kHz calls into eight subtypes.
The interface is in Spanish.

![SqueakID](usv_app/captura_interfaz.png)

## Install (Windows 10/11, 64 bits)

1. Download [SqueakID_instalador.exe](https://github.com/maRce10/SqueakID/releases/latest/download/SqueakID_instalador.exe).
2. Double-click it. If Windows shows "Windows protected your PC", choose **More info** → **Run anyway** (the installer is
   not digitally signed).
3. Choose **Install for me only** and follow the steps.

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
| `usv_app/` | Windows program (interface, installer script) and its manual in Spanish |
| `usvtools/` | R package, Shiny app, detection engine (`inst/python/usvdetect.py`) and models (`dist/modelos_usv/`) |
| `website/` | Quarto website: installation, manual, models, performance and running time |

The Windows installer is built by GitHub Actions and published as a release. The version comes from `usv_app/setup.iss`.
Versions up to 0.5.0 were called "Analizar VUS".

Website: <https://marce10.github.io/SqueakID/>. This repository only has the software and the models it uses. The research
behind them (recordings, training and comparison of models) is in
[rat_vocalization_alcohol](https://github.com/maRce10/rat_vocalization_alcohol) and its [site](https://marce10.github.io/rat_vocalization_alcohol/).

Developed at the Centro de Investigación en Neurociencias, Universidad de Costa Rica.
