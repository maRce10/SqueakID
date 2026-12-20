<p align="center"><img src="../website/figures/logo.png" alt="SqueakID" width="380"></p>

# SqueakID

Programa de escritorio para Windows, Mac y Ubuntu que **detecta y clasifica vocalizaciones ultrasónicas (VUS) de 50 kHz de ratas** en grabaciones de audio, y también **cuenta las VUS de 22 kHz**. Fue desarrollado en el proyecto C3188 del Centro de Investigación en Neurociencias de la Universidad de Costa Rica.

![interfaz](captura_interfaz.png)

El programa está en **español, inglés y portugués**. El idioma se escoge arriba a la derecha y el programa lo recuerda; la primera vez usa el idioma de la computadora. El botón **Acerca de SqueakID**, arriba junto al logo, muestra la versión y su fecha, el autor, los enlaces al sitio web y al código, dónde informar de un problema y cómo citar el programa.

## Contenido

- [Instalación](#instalación)
- [Formato de las grabaciones](#formato-de-las-grabaciones)
- [Cómo usarlo](#cómo-usarlo)
- [Resultados](#resultados)
- [Desempeño](#desempeño)
- [Modelos](#modelos)
- [Cómo se genera el instalador](#cómo-se-genera-el-instalador)

## Instalación

| Computadora | Instalador |
|---|---|
| Windows 10 u 11 (64 bits) | [SqueakID_instalador.exe](https://github.com/maRce10/SqueakID/releases/latest/download/SqueakID_instalador.exe) |
| Mac con chip Apple (M1 o posterior) | [SqueakID_mac_apple_silicon.dmg](https://github.com/maRce10/SqueakID/releases/latest/download/SqueakID_mac_apple_silicon.dmg) |
| Mac con procesador Intel | [SqueakID_mac_intel.dmg](https://github.com/maRce10/SqueakID/releases/latest/download/SqueakID_mac_intel.dmg) |
| Ubuntu 22.04 o posterior | [SqueakID_ubuntu_amd64.deb](https://github.com/maRce10/SqueakID/releases/latest/download/SqueakID_ubuntu_amd64.deb) |
| Ubuntu con tarjeta gráfica NVIDIA (mucho más rápido) | [SqueakID_ubuntu_amd64_nvidia.deb](https://github.com/maRce10/SqueakID/releases/latest/download/SqueakID_ubuntu_amd64_nvidia.deb) |

Los pasos 1 a 3 son para Windows; más abajo están los de [Mac](#mac) y [Ubuntu](#ubuntu).

Requisitos: unos 2 GB de espacio libre y 8 GB de RAM o más (las grabaciones largas se cargan completas en memoria). No hace falta tener Python ni R, y el programa funciona sin internet una vez instalado.

### 1. Descargar el instalador

**Descarga directa:** [SqueakID_instalador.exe](https://github.com/maRce10/SqueakID/releases/latest/download/SqueakID_instalador.exe) (unos 195 MB). No hace falta cuenta de GitHub.

Ese enlace siempre baja la versión más reciente. También puede abrir la página de [versiones (Releases)](https://github.com/maRce10/SqueakID/releases/latest) y hacer clic en `SqueakID_instalador.exe` en la sección **Assets**.

El navegador puede advertir que el archivo "no se descarga con frecuencia" o "podría ser peligroso", porque no está firmado digitalmente. En Edge: pase el ratón sobre la descarga → **⋯** → **Conservar** → **Mostrar más** → **Conservar de todas formas**. En Chrome: **Descargar de todas formas** (o **Conservar**).

### 2. Instalar

1. Haga doble clic en `SqueakID_instalador.exe`.
2. Windows puede mostrar el aviso azul **"Windows protegió su PC"**, porque el instalador no está firmado digitalmente. Haga clic en **Más información** y luego en **Ejecutar de todas formas**.
3. Si pregunta para quién instalar, escoja **Instalar solo para mí**: así no necesita permisos de administrador. (Con "para todos los usuarios" se instala en `C:\Archivos de programa` y pide la contraseña de administrador.)
4. Acepte la carpeta propuesta, marque **Crear un acceso directo en el escritorio** si lo quiere y presione **Instalar**. Tarda uno o dos minutos.
5. Al final deje marcado **Abrir SqueakID** y presione **Finalizar**.

### 3. Abrir el programa

Busque **SqueakID** en el menú Inicio o use el acceso directo del escritorio. La primera vez puede tardar hasta un minuto en abrir mientras carga los modelos; las siguientes es más rápido. Para probarlo, analice una grabación corta con la opción **Contar VUS de 50 kHz** (ver [Cómo usarlo](#cómo-usarlo)).

El programa usa la tarjeta gráfica solo si la versión de PyTorch incluida la reconoce; si no, usa el procesador, lo que es más lento pero da los mismos resultados.

### Mac

1. Abra el archivo `.dmg` y arrastre **SqueakID** a la carpeta **Aplicaciones**. (Para saber qué Mac tiene: menú Apple → **Acerca de esta Mac**.)
2. Abra SqueakID desde Aplicaciones. La primera vez macOS avisa que no puede verificar el programa: presione **Listo** (no lo mueva a la papelera).
3. En *Configuración del Sistema → Privacidad y seguridad*, baje hasta el mensaje sobre SqueakID y presione **Abrir de todos modos**. Solo hace falta una vez.

Si macOS dice que SqueakID "está dañado", abra la **Terminal**, pegue `xattr -dr com.apple.quarantine /Applications/SqueakID.app` y vuelva a abrirlo.

### Ubuntu

En una terminal, en la carpeta de la descarga: `sudo apt install ./SqueakID_ubuntu_amd64.deb` (o `./SqueakID_ubuntu_amd64_nvidia.deb` para el paquete de tarjetas NVIDIA, que necesita el controlador 525 o posterior; instalar uno reemplaza al otro). Después abra **SqueakID** desde el menú de aplicaciones o con el comando `squeakid`.

### Actualizar o desinstalar

- **Actualizar:** descargue el instalador nuevo desde el mismo enlace y ejecútelo encima; reemplaza la versión anterior y no hace falta desinstalar antes.
- **Desinstalar:** en Windows, Configuración → Aplicaciones → **SqueakID** → Desinstalar; en Mac, arrastre SqueakID a la papelera; en Ubuntu, `sudo apt remove squeakid`. Los resultados que guardó en otras carpetas no se borran.

### Si algo falla

- **El antivirus borra o bloquea el `.exe`:** es un falso positivo frecuente con programas empaquetados con PyInstaller. Restaure el archivo desde la cuarentena del antivirus o pida al encargado de informática que lo permita.
- **El enlace de descarga da error 404:** se está publicando una versión nueva. Intente más tarde o abra la página de [versiones](https://github.com/maRce10/SqueakID/releases).
- **El programa se cierra o se queda sin memoria con grabaciones largas:** cierre otros programas o use una computadora con más RAM.

## Formato de las grabaciones

Los modelos se entrenaron con espectrogramas de grabaciones a **250 kHz**: ventanas de 1.024 ms, de 15 a 120 kHz. Las vocalizaciones de 50 kHz ocupan entre 30 y 115 kHz.

| | Requisito |
|---|---|
| **Formato del archivo** | WAV, FLAC o AIFF (`.wav`, `.flac`, `.aif`, `.aiff`; también `.w64`, `.rf64`), en mayúsculas o minúsculas |
| **Frecuencia de muestreo** | **250 kHz**. Las grabaciones a otras frecuencias (150 kHz o más) hay que **homogeneizarlas** primero con el botón del programa (ver abajo); el programa no analiza nada que no esté a 250 kHz |
| **Canales** | Cualquier número. En grabaciones de varios canales se analiza el **primer canal**; no hace falta convertirlas |
| **Profundidad** | Cualquiera (16 o 24 bits, enteros o punto flotante) |
| **Duración** | Cualquiera. Se puede analizar solo los primeros minutos |

### Revisión del formato y homogeneización

Se pueden agregar grabaciones de **150 kHz o más**. Los modelos trabajan a 250 kHz, así que el programa primero convierte las demás: **solo analiza grabaciones (o copias) a 250 kHz**, la frecuencia de todas las grabaciones con que se entrenaron los modelos. Para que nadie analice por error grabaciones en otro formato:

1. **Al agregar grabaciones** (archivos o carpeta), el programa revisa en ese momento la frecuencia de muestreo de cada una. En la lista, cada grabación queda marcada:
   - **✓** lista (a 250 kHz), o ya homogeneizada antes (se analiza su copia a 250 kHz);
   - **⚠** no está a 250 kHz: hay que homogeneizarla;
   - **✗** no se puede analizar (menos de 150 kHz o archivo dañado). El programa ofrece quitarlas de la lista.

   Debajo de la lista, un mensaje en verde o rojo resume el estado.
2. Si hay grabaciones con **⚠**, el programa avisa que hay que **homogeneizarlas** y pregunta si hacerlo ahora. También se puede hacer después con el botón **Homogeneizar (convertir a 250 kHz)**.
3. **Homogeneizar** guarda una copia a 250 kHz (primer canal, FLAC de 16 bits) de cada grabación con ⚠, en una subcarpeta **`copies_250kHz`** dentro de la carpeta de esa grabación. Los originales no se modifican, y las grabaciones que ya están a 250 kHz no se copian. Cada subcarpeta tiene un `conversion.csv` con la ruta original, la frecuencia y los canales originales y el ajuste hecho.
4. El botón **Analizar** no corre los modelos mientras haya grabaciones con ⚠ o ✗. Al analizar, el programa usa automáticamente las copias a 250 kHz en lugar de los originales.

**Cómo distingue el programa originales y copias:** la lista siempre muestra las grabaciones originales. Para cada original que no está a 250 kHz, el programa busca su copia en `copies_250kHz/<nombre>.flac`, en la misma carpeta del original, y comprueba en el `conversion.csv` de esa subcarpeta que fue hecha a partir de ese archivo y después de su última modificación. Si la copia es válida, el original queda con ✓ y al analizar se usa la copia; los originales a 250 kHz se analizan tal cual. Si en la lista quedan a la vez un original y su copia, se analiza una sola vez.

Antes de la versión 0.7.0 la subcarpeta se llamaba `convertidas_250kHz`; el programa sigue reconociendo esas copias. Si después vuelve a agregar la misma carpeta, el programa encuentra las copias ya hechas y no las vuelve a convertir. Solo lo hace si el original cambió. Al agregar una carpeta con subcarpetas, las carpetas `copies_250kHz` se omiten, para no contar dos veces la misma grabación.

**Grabaciones de varios canales:** se analiza siempre el **primer canal**, tanto en grabaciones a 250 kHz (que no se convierten) como en las copias homogeneizadas. Si el micrófono de la rata está en otro canal, separe ese canal antes (por ejemplo en Audacity o Raven).

**Limitación importante:** remuestrear no recupera información que la grabación no tiene. Una grabación a una frecuencia *f* solo contiene sonidos de hasta *f*/2. Por eso:

- de **230 kHz en adelante** se conserva toda la banda que usan los modelos;
- **entre 150 y 230 kHz** falta la parte alta de la banda (por ejemplo, por encima de 96 kHz en grabaciones a 192 kHz), y se pueden perder o clasificar mal las llamadas más agudas. Hay que interpretar esos resultados con cautela y, de ser posible, grabar a 250 kHz.

Prueba con una grabación de 3 minutos, analizada tal cual a 250 kHz y después convertida a 192 kHz y estéreo y homogeneizada de nuevo a 250 kHz:

| Análisis | 250 kHz original | 192 kHz remuestreada |
|---|---|---|
| Contar VUS de 50 kHz (detector de la versión 0.2.0) | 57 | 49 (−14 %) |
| Clasificar VUS de 50 kHz (VUS) | 59 | 61; 57 coinciden con las del original, y el 93 % de ellas tiene el mismo subtipo |

## Cómo usarlo

1. **Grabaciones:** use "Agregar archivos..." o "Agregar carpeta...". Si la carpeta tiene grabaciones en subcarpetas, el programa pregunta si incluirlas (marque *incluir subcarpetas* para incluirlas sin preguntar). Si el programa avisa que hay grabaciones que no están a 250 kHz, responda **Sí** para homogeneizarlas (ver [Revisión del formato y homogeneización](#revisión-del-formato-y-homogeneización)). Siga cuando el mensaje debajo de la lista esté en verde.
2. **Carpeta de resultados:** escoja dónde guardar los resultados.
3. **Opciones:**
   - *Análisis*:
     - **Contar VUS de 50 kHz (rápido)**: cuenta las VUS de 50 kHz sin subtipos con el detector liviano.
     - **Contar VUS de 22 kHz (rápido)**: cuenta las VUS de 22 kHz (llamadas largas entre 20 y 30 kHz) con su propio detector liviano.
     - **Contar VUS de 50 y de 22 kHz (rápido)**: corre los dos contadores.
     - **Clasificar VUS de 50 kHz en subtipos**: detecta las VUS de 50 kHz y las clasifica (más lento).
     - **Clasificar VUS de 50 kHz en subtipos y contar VUS de 22 kHz**: corre la clasificación de 50 kHz y el contador de 22 kHz.
   - *Las grabaciones tienen burucha*: márquela si las grabaciones son con burucha. Si además el análisis incluye las VUS de 22 kHz, el programa muestra una **precaución**: el desempeño del contador de 22 kHz con burucha es pobre (solo se validó sin burucha; ver [Desempeño](#desempeño)). Al presionar Analizar pregunta si seguir de todos modos, y deja la precaución en `WARNING_22kHz.txt`. Los modelos de 50 kHz funcionan con y sin burucha; sin burucha, el contador de 50 kHz aplica además un filtro de falsos positivos (ver [Desempeño](#desempeño)).
   - *Resultados*: solo las tablas de anotaciones, o también el resumen por grabación.
   - *Formato de las tablas de resultados*: **Excel (.xlsx)** (por defecto) o **CSV (.csv)**. Las tablas de selección de Raven son siempre de texto.
   - *Analizar solo los primeros ... minutos* (0 = toda la grabación).
   - *Usar la tarjeta gráfica si hay una y es más rápida que el procesador* (marcada por defecto): en Ubuntu, el paquete NVIDIA usa una tarjeta NVIDIA; en Windows, el programa prueba la tarjeta gráfica y la usa solo si es más rápida. En Mac se usa el procesador. Los resultados son los mismos; el mensaje final dice qué se usó.
4. Presione **Analizar**. La barra de progreso avanza también dentro de cada grabación y muestra el porcentaje y el tiempo que falta (estimado). "Cancelar" detiene el análisis al terminar la grabación en curso; las grabaciones ya analizadas quedan guardadas.

Tiempos aproximados en una computadora sin tarjeta gráfica, para una grabación de 15 min: clasificar unos 2.5 min; cada contador (50 o 22 kHz) alrededor de 1 min.

### Contar VUS (paso a paso)

1. Abra **SqueakID** y agregue las grabaciones con **Agregar carpeta...** (marque *incluir subcarpetas* si están en varias carpetas).
2. Si el programa avisa que hay grabaciones que no están a 250 kHz, presione **Sí** para homogeneizarlas. Espere a que termine; el mensaje debajo de la lista debe quedar en verde. Si alguna queda con ✗, quítela de la lista con **Quitar seleccionadas**.
3. En **2. Carpeta donde guardar los resultados**, presione **Escoger...**.
4. En **3. Opciones** escoja **Contar VUS de 50 kHz**, **Contar VUS de 22 kHz** o **Contar VUS de 50 y de 22 kHz**, marque **Las grabaciones tienen burucha** si corresponde, y escoja **Anotaciones y resumen por grabación**. Deje *Analizar solo los primeros … minutos* en 0, o ponga el mismo número de minutos para todas las sesiones si quiere compararlas con la misma duración.
5. Presione **Analizar** y, al terminar, **Abrir la carpeta de resultados**.
6. Los conteos están en `call_counts.xlsx` (`call_counts_22kHz.xlsx` para las de 22 kHz; con las dos, también en `summary_50_and_22kHz.xlsx`): número de VUS, minutos analizados y **VUS por minuto** de cada grabación. Para revisar las detecciones, abra cada grabación en Raven con su tabla `<grabación>.Table.1.selections.txt` (si cuenta las de 50 y las de 22 kHz, las dos están en esa tabla; si cuenta solo las de 22 kHz, la tabla es `<grabación>.22kHz.Table.1.selections.txt`).

Con grabaciones que originalmente estaban por debajo de 230 kHz (por ejemplo, 192 kHz), "Contar VUS de 50 kHz" puede encontrar menos VUS (−14 % en la prueba de arriba). Si necesita conteos comparables, use **Clasificar VUS de 50 kHz** y tome el total de `subtype_counts.xlsx`, que también trae VUS por minuto. No compare directamente conteos de grabaciones hechas a distintas frecuencias de muestreo.

## Resultados

Las tablas de resultados se guardan en Excel (`.xlsx`) o, si se escoge en *Formato de las tablas de resultados*, en CSV (`.csv`), con el mismo nombre.

| Archivo | Contenido |
|---|---|
| `<grabación>.Table.1.selections.txt` | Tabla de selección de Raven (solo encabezados si no hubo detecciones): una fila por VUS (columnas abajo). Si se analizan las VUS de 50 y las de 22 kHz, **las dos van en esta misma tabla**, en orden de tiempo |
| `all_calls.xlsx` | Todas las VUS de todas las grabaciones |
| `subtype_counts.xlsx` | VUS de cada subtipo por grabación, total, minutos analizados y VUS por minuto (opción resumen) |
| `subtype_proportions.xlsx` | Proporción de cada subtipo por grabación (opción resumen) |
| `call_counts.xlsx` | VUS, minutos y VUS por minuto por grabación (contar VUS de 50 kHz, con resumen) |
| `all_calls_22kHz.xlsx`, `call_counts_22kHz.xlsx` | Lo mismo para las VUS de 22 kHz |
| `<grabación>.22kHz.Table.1.selections.txt` | Tabla de selección de Raven cuando se cuentan solo las VUS de 22 kHz |
| `summary_50_and_22kHz.xlsx` | Cuando se analizan las dos: VUS de 50 kHz y de 22 kHz, minutos y VUS por minuto de cada una, por grabación (con resumen) |
| `WARNING_22kHz.txt` | Solo si se contaron VUS de 22 kHz en grabaciones marcadas con burucha: recuerda que el desempeño con burucha es pobre |
| `format_adjustments.xlsx` | Grabaciones analizadas a partir de su copia a 250 kHz (con la ruta de la copia) y grabaciones de varios canales (se analizó el canal 1), si las hay |
| `errors.xlsx` | Grabaciones que no se pudieron analizar y por qué (si las hay) |

**Columnas de las tablas de selección:** las habituales de Raven (`Selection`, `View`, `Channel`, `Begin Time (s)`, `End Time (s)`, `Low Freq (Hz)`, `High Freq (Hz)`) y además:

| Columna | Contenido |
|---|---|
| `Begin File` | Nombre de la grabación |
| `Begin Path` | Ruta completa de la grabación |
| `call_type` | `50 kHz` o `22 kHz` |
| `subtype`, `sequence`, `confidence` | Solo si se clasifica: subtipo, secuencia de sub-unidades y confianza de cada VUS de 50 kHz (vacías en las de 22 kHz, cuyas cajas van de 15 a 35 kHz) |

Antes de la versión 0.8.0 las VUS de 22 kHz iban siempre en una tabla aparte, y las tablas no tenían las columnas `Begin File`, `Begin Path` y `call_type`.

Todos los archivos de resultados (nombres, columnas y notas) salen en **inglés**, sea cual sea el idioma del programa, para que se puedan unir tablas hechas por distintas personas: `file` (grabación), `path` (ruta), `minutes` (minutos analizados), `USVs` (VUS), `USVs_per_minute` (VUS por minuto), `total` (todos los subtipos). Antes de la versión 0.8.0 algunos nombres salían en el idioma del programa.

**Todos los resultados se refieren a la grabación original**, también cuando se analizó su copia homogeneizada a 250 kHz: los nombres de las tablas, la columna `file` y la columna `path` son los del original, y los tiempos son los mismos (remuestrear no cambia los tiempos), así que las tablas de Raven se pueden abrir sobre el original o sobre la copia. `format_adjustments.xlsx` indica qué grabaciones se analizaron a partir de su copia y dónde está. Si dos grabaciones de carpetas distintas tienen el mismo nombre, la segunda lleva `_2` en sus resultados (la columna `path` dice cuál es cuál).

Las cuentas son de **llamadas completas**: las sub-unidades a menos de 5 ms entre sí forman una sola llamada.

Subtipos: `flat`, `trill`, `complex` y los compuestos `complex-flat`, `complex-trills`, `step-flat`, `step-flat trills` y `step-trills trills`.

## Desempeño

Evaluado en 18 grabaciones de prueba independientes con burucha, que no se usaron para entrenar:

- Detecta el 93 % de las vocalizaciones, y el 89 % de las detecciones son vocalizaciones reales.
- Subtipo correcto en el 83 % de los casos (kappa 0.75; flat 80 %, trill 84 %, subtipos compuestos 32–73 %). Los subtipos compuestos poco frecuentes deben interpretarse con cautela.
- Las proporciones de subtipos por grabación coinciden en un 95 % (mediana) con la clasificación manual.
- Desde la versión 0.6.0 el programa se llama **SqueakID** (antes "Analizar VUS"). El instalador nuevo reemplaza la versión anterior y quita sus accesos directos.

**Contar VUS de 50 kHz** (detector liviano; una llamada se cuenta como acierto si se solapa al menos 50 % con la anotada; las de 22 kHz no cuentan):

| Grabaciones de prueba | Detecta | Detecciones reales | F1 |
|---|---|---|---|
| Con burucha (29 grabaciones) | 93 % | 90 % | 0.92 |
| Sin burucha (campo abierto, 4 grabaciones) | 89 % | 76 % | 0.82 |

**Filtro de falsos positivos.** Cuando la casilla *Las grabaciones tienen burucha* **no** está marcada, cada detección de 50 kHz pasa por un segundo filtro: una regresión logística que, con 24 medidas de la detección (probabilidades del detector, duración, frecuencia pico y su variación, ancho de banda, relación señal/ruido, detecciones vecinas, etc.), decide si es una llamada o una detección falsa. Los números de arriba ya lo incluyen. Las detecciones de más sin burucha están casi todas en dos grabaciones, posiblemente con llamadas que no se anotaron.

**Contar VUS de 22 kHz** (detector liviano entrenado solo con llamadas de 22 kHz):

| Grabaciones de prueba | Detecta | Detecciones reales | F1 |
|---|---|---|---|
| Sin burucha (4 grabaciones, 46 llamadas) | 91 % | 79 % | 0.85 |
| Con burucha (11 grabaciones, 14 llamadas) | 21 % | 38 % | 0.27 |

**No está validado en grabaciones con burucha**: allí hay muy pocas llamadas de 22 kHz anotadas para entrenar y evaluar (51 y 14), y son cortas y distintas de las de campo abierto. Si lo usa en grabaciones con burucha, revise las detecciones en Raven.

## Modelos

Los modelos están en `usvtools/dist/modelos_usv/` y se incluyen dentro del instalador:

| Archivos | Modelo |
|---|---|
| `full0_det.pt`, `full0_sub.pt`, `full0_call.pt` | Clasificador: detector de sub-unidades (CNN + GRU), CNN de sub-unidades y CNN de la llamada completa |
| `detector_liviano_1.pt`, `detector_liviano_2.pt`, `detector_liviano.json` | Detector liviano de llamadas completas de 50 kHz (todo el espectrograma, 15–120 kHz) y sus umbrales, para contar VUS de 50 kHz. Es un solo modelo para grabaciones **con y sin burucha**, entrenado en jaula con burucha y en campo abierto sin burucha |
| `contador_22khz_1.pt`, `contador_22khz_2.pt`, `contador_22khz.json` | Detector liviano de llamadas de 22 kHz (filtro 15–35 kHz) y sus umbrales, para contar VUS de 22 kHz |
| `usvtools/inst/python/rule_lookup.json` | Reglas de secuencia de sub-unidades → subtipo |

El desarrollo de los modelos (grabaciones, entrenamiento y comparación de versiones) está en el sitio de investigación: [Rat vocalization models](https://marce10.github.io/rat_vocalization_alcohol/).

## Cómo se genera el instalador

El flujo `.github/workflows/build.yml` corre en GitHub Actions (Windows, macOS con chip Apple, macOS con Intel y Ubuntu) cuando cambian `usv_app/`, el motor (`usvtools/inst/python/`) o los modelos en la rama `master`. Para cada sistema:

1. comprueba que no falte ninguna traducción (`tests/check_translations.py`) y que la versión sea la misma en `usv_gui.py`, `setup.iss` y `usvtools/DESCRIPTION`;
2. empaqueta el programa con PyInstaller (`usv_gui.spec`), con Python 3.11 y PyTorch para procesador;
3. lo prueba: `SqueakID --selftest informe.txt` abre la ventana en los tres idiomas, carga todos los modelos y analiza una grabación sintética;
4. arma el instalador (Inno Setup, `.dmg` o `.deb`) y prueba el programa instalado. En Windows prueba también la actualización desde "Analizar VUS" 0.5.0.

Si los cuatro pasan, los publica en el Release `v<versión>`. Para probar cambios sin publicar, súbalos a la rama `build-test`. Para sacar una versión nueva, cambie la versión en los tres archivos del paso 1, la fecha (`RELEASE_DATE` en `usv_gui.py`) y las novedades en `.github/release_notes.md`.

Archivos de esta carpeta: `usv_gui.py` (interfaz, tkinter), `usv_gui.spec` (PyInstaller), `setup.iss` (Inno Setup), `build_deb.sh` (paquete de Ubuntu), `icon.png`, `logo.png` y `logo_small.png` (hechos a partir de `logo.jpeg`), `suwo_lab.png` (logo del laboratorio, hecho a partir de `suwo_logo.png`). El motor de análisis es `usvtools/inst/python/usvdetect.py` y los textos traducidos están en `usvtools/inst/python/translations.json`.
