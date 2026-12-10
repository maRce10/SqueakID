# texts in Spanish (source), English or Portuguese: inst/python/translations.json, shared with the Windows / macOS / Ubuntu program
.usv_texts <- local({
  x <- NULL
  function() { if (is.null(x)) x <<- jsonlite::fromJSON(system.file("python", "translations.json", package = "usvtools"), simplifyVector = FALSE); x }
})
.tr <- function(text, ..., lang = getOption("usvtools.language", "es")) {
  s <- if (identical(lang, "es")) text else { t <- .usv_texts()[[text]][[lang]]; if (is.null(t)) text else t }
  a <- list(...)
  for (k in names(a)) s <- gsub(paste0("{", k, "}"), as.character(a[[k]]), s, fixed = TRUE)
  s
}

#' Language of the messages and results tables
#'
#' Sets the language of the messages, of the column names of the results tables and of the interface opened by
#' \code{usv_app()}, for the current R session. Spanish is the default.
#' @param language \code{"es"} (Spanish), \code{"en"} (English) or \code{"pt"} (Portuguese). If missing, the language
#'   is not changed.
#' @return the language in use (invisibly when it is changed).
#' @export
#' @examples
#' usv_language()
#' usv_language("en")
usv_language <- function(language) {
  if (missing(language)) return(getOption("usvtools.language", "es"))
  language <- match.arg(language, c("es", "en", "pt"))
  options(usvtools.language = language)
  invisible(language)
}
