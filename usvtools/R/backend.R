# Python back end (deep learning models run in Python through reticulate)

.env_name <- "usvtools"

#' Folder where the model files are stored
#' @export
usv_models_dir <- function() {
  d <- getOption("usvtools.models", Sys.getenv("USVTOOLS_MODELS"))
  if (!nzchar(d)) d <- file.path(tools::R_user_dir("usvtools", "data"), "models")
  normalizePath(d, winslash = "/", mustWork = FALSE)
}

.use_python <- function() {
  py <- getOption("usvtools.python", Sys.getenv("USVTOOLS_PYTHON"))
  if (nzchar(py)) reticulate::use_python(py, required = TRUE)
  else reticulate::use_virtualenv(.env_name, required = TRUE)
}

.usv_py <- local({
  mod <- NULL
  function() {
    if (is.null(mod)) {
      .use_python()
      mod <<- reticulate::import_from_path("usvdetect", system.file("python", package = "usvtools"), convert = TRUE)
    }
    mod$usv_i18n$set_lang(getOption("usvtools.language", "es"))
    mod
  }
})

#' Install the Python back end (run once per computer)
#'
#' Creates a Python virtual environment called "usvtools" with PyTorch (CPU version, or the CUDA
#' version if \code{gpu = TRUE}) and the other packages required. Installs Python first if needed.
#' Requires internet access (about 1 GB download).
#' @param gpu logical; install the NVIDIA GPU (CUDA) version of PyTorch.
#' @export
usv_install <- function(gpu = FALSE) {
  if (!reticulate::virtualenv_exists(.env_name)) {
    py <- tryCatch(reticulate::virtualenv_starter("3.9"), error = function(e) NULL)
    if (is.null(py)) {
      message(.tr("Instalando Python 3.11..."))
      py <- reticulate::install_python(version = "3.11")
    }
    reticulate::virtualenv_create(.env_name, python = py)
  }
  idx <- if (gpu) "https://download.pytorch.org/whl/cu121" else "https://download.pytorch.org/whl/cpu"
  message(.tr("Instalando PyTorch (puede tardar varios minutos)..."))
  reticulate::virtualenv_install(.env_name, c("torch"), pip_options = c("--index-url", idx))
  reticulate::virtualenv_install(.env_name, c("numpy", "scipy", "pandas", "soundfile", "openpyxl"))
  message(.tr("Listo. Ahora instale los modelos con usv_install_models()."))
  invisible(TRUE)
}

#' Install the model files
#'
#' Copies the model files (classifier *_det.pt, *_sub.pt, *_call.pt; counters detector_liviano* and
#' contador_22khz*) from a folder or a .zip file to \code{usv_models_dir()}. Without \code{path}, downloads
#' modelos_usv.zip (about 170 MB) from the latest release on GitHub.
#' @param path folder or .zip file with the model files; NULL to download them.
#' @export
usv_install_models <- function(path = NULL) {
  if (is.null(path)) {
    path <- file.path(tempdir(), "modelos_usv.zip"); op <- options(timeout = max(1800, getOption("timeout"))); on.exit(options(op))
    message(.tr("Descargando los modelos (unos 50 MB)..."))
    utils::download.file("https://github.com/maRce10/SqueakID/releases/latest/download/modelos_usv.zip", path, mode = "wb")
  }
  if (grepl("\\.zip$", path, ignore.case = TRUE)) {
    tmp <- file.path(tempdir(), "usv_models"); utils::unzip(path, exdir = tmp); path <- tmp
  }
  f <- list.files(path, pattern = "(_(det|sub|call)\\.pt|(detector_liviano|contador_22khz).*\\.(pt|json))$", full.names = TRUE, recursive = TRUE)
  if (!length(f)) stop(.tr("No se encontraron archivos de modelos en {d}", d = path))
  d <- usv_models_dir(); dir.create(d, recursive = TRUE, showWarnings = FALSE)
  file.copy(f, d, overwrite = TRUE)
  message(.tr("{n} archivos de modelos copiados a {d}", n = length(f), d = d))
  invisible(d)
}

#' Check that the back end and the models are installed
#' @export
usv_check <- function() {
  ok <- TRUE
  py <- tryCatch(.usv_py(), error = function(e) { message("Python: ", conditionMessage(e)); NULL })
  if (is.null(py)) { message("x ", .tr("Python / PyTorch no disponible: ejecute usv_install()")); ok <- FALSE }
  else {
    message("v ", .tr("Python y PyTorch disponibles"), " (", if (py$torch$cuda$is_available()) "GPU" else "CPU", ")")
    n <- length(py$find_model_sets(usv_models_dir()))
    if (n == 0) { message("x ", .tr("No hay modelos en {d}: ejecute usv_install_models()", d = usv_models_dir())); ok <- FALSE }
    else message("v ", .tr("Modelos instalados en {d}", d = usv_models_dir()))
  }
  invisible(ok)
}
