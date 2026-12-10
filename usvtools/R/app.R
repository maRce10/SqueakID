#' Point-and-click interface
#'
#' Opens the interface in the web browser: choose recordings (files or a whole folder), the output folder
#' and the type of results, then press "Analizar".
#' @param language \code{"es"} (Spanish), \code{"en"} (English) or \code{"pt"} (Portuguese); it can also be changed in the interface.
#' @param files optional recordings already selected when the interface opens.
#' @param out_dir optional output folder already selected.
#' @param launch.browser open the browser automatically.
#' @param port port of the local web server (NULL = random).
#' @export
usv_app <- function(files = NULL, out_dir = NULL, launch.browser = TRUE, port = NULL, language = usv_language()) {
  usv_language(language)
  shiny::shinyOptions(usv_files = files, usv_out = out_dir)
  shiny::runApp(system.file("app", package = "usvtools"), launch.browser = launch.browser, port = port)
}

#' Create a desktop shortcut that opens the interface (Windows)
#' @export
usv_create_shortcut <- function() {
  desk <- file.path(Sys.getenv("USERPROFILE", path.expand("~")), "Desktop")
  if (!dir.exists(desk)) desk <- file.path(path.expand("~"), "Desktop")
  rs <- normalizePath(file.path(R.home("bin"), if (.Platform$OS.type == "windows") "Rscript.exe" else "Rscript"), mustWork = FALSE)
  if (.Platform$OS.type == "windows") {
    f <- file.path(desk, "SqueakID.bat")
    writeLines(c("@echo off", paste0("title SqueakID (", .tr("no cierre esta ventana mientras usa el programa"), ")"),
                 sprintf("\"%s\" -e \"usvtools::usv_app(language = '%s')\"", rs, usv_language())), f)
  } else {
    f <- file.path(desk, "squeakid.sh")
    writeLines(c("#!/bin/sh", sprintf("\"%s\" -e \"usvtools::usv_app(language = '%s')\"", rs, usv_language())), f); Sys.chmod(f, "755")
  }
  message(.tr("Acceso directo creado: {f}", f = f))
  invisible(f)
}

# native file / folder dialogs (the app runs on the same computer)
.choose_files <- function() {
  if (.Platform$OS.type == "windows")
    return(utils::choose.files(caption = .tr("Escoja las grabaciones"), multi = TRUE,
                               filters = rbind(c("Audio (*.wav, *.flac, *.aiff)", "*.wav;*.flac;*.aif;*.aiff;*.WAV;*.FLAC;*.AIF;*.AIFF"), c(.tr("Todos"), "*.*"))))
  tcltk::tk_choose.files(caption = .tr("Escoja las grabaciones"), multi = TRUE,
                         filters = matrix(c("Audio", ".wav .flac .aif .aiff .WAV .FLAC .AIF .AIFF"), 1))
}
.choose_dir <- function(caption) {
  if (.Platform$OS.type == "windows") return(utils::choose.dir(caption = caption))
  d <- tcltk::tk_choose.dir(caption = caption); if (is.na(d) || !nzchar(d)) NA_character_ else d
}
