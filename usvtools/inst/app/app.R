# usvtools: interface to detect and classify 50-kHz USVs
library(shiny)
choose_files <- usvtools:::.choose_files
choose_dir <- usvtools:::.choose_dir
tr <- usvtools:::.tr
nm <- function(values, labels) stats::setNames(values, vapply(labels, tr, ""))

ui <- fluidPage(
  tags$head(tags$style(HTML("
    body { font-size: 15px; } .step { background: #f6f8fa; border-radius: 8px; padding: 12px 16px; margin-bottom: 14px; }
    .step h4 { margin-top: 0; } .muted { color: #666; font-size: 13px; } #go { font-size: 18px; padding: 8px 30px; }
    pre { max-height: 220px; overflow-y: auto; }"))),
  div(style = "float: right; margin-top: 10px;", selectInput("lang", "Idioma / Language / Língua", c("Español" = "es", "English" = "en", "Português" = "pt"),
                                                             selected = usvtools::usv_language(), width = "200px")),
  uiOutput("main")
)

# interface in the chosen language; v(id, default) keeps what the user had chosen when the language changes
main_ui <- function(v) tagList(
  titlePanel(paste0("SqueakID: ", tr("vocalizaciones ultrasónicas de 50 kHz (detección y subtipos) y de 22 kHz (conteo)"))),
  fluidRow(
    column(5,
      div(class = "step", h4(tr("1. Grabaciones")),
          actionButton("pick_files", tr("Escoger archivos..."), icon = icon("file-audio")),
          actionButton("pick_folder", tr("Escoger una carpeta..."), icon = icon("folder-open")),
          checkboxInput("recursive", tr("incluir subcarpetas"), v("recursive", FALSE)),
          actionButton("clear", tr("Quitar todas"), class = "btn-sm"),
          p(class = "muted", tr("Grabaciones wav, flac o aiff a 250 kHz. El formato se revisa al agregarlas; las que no estén a 250 kHz hay que homogeneizarlas. En grabaciones de varios canales se analiza el primero.")),
          uiOutput("fmt"),
          actionButton("homog", tr("Homogeneizar (convertir a 250 kHz)"), icon = icon("wave-square"))),
      div(class = "step", h4(tr("2. Carpeta donde guardar los resultados")),
          actionButton("pick_out", tr("Escoger..."), icon = icon("folder")),
          verbatimTextOutput("out_dir", placeholder = TRUE)),
      div(class = "step", h4(tr("3. Opciones")),
          radioButtons("task", tr("Análisis"),
                       nm(c("count50", "count22", "count50_22", "classify50", "classify50_count22"),
                          c("Contar VUS de 50 kHz (rápido)", "Contar VUS de 22 kHz (rápido)", "Contar VUS de 50 y de 22 kHz (rápido)",
                            "Clasificar VUS de 50 kHz en subtipos", "Clasificar VUS de 50 kHz en subtipos y contar VUS de 22 kHz")),
                       selected = v("task", "classify50")),
          checkboxInput("bedding", tr("Las grabaciones tienen burucha"), v("bedding", FALSE)),
          conditionalPanel("input.bedding && input.task.indexOf('22') >= 0", div(class = "alert alert-warning",
            tr("⚠ Precaución: el contador de VUS de 22 kHz tiene un desempeño pobre en grabaciones con burucha (solo se validó sin burucha)."))),
          radioButtons("what", tr("Resultados"),
                       nm(c("ann", "sum"), c("Solo las anotaciones (tablas de selección de Raven)",
                                             "Anotaciones y resumen por grabación (VUS por minuto y, si se clasifica, por subtipo)")), selected = v("what", "sum")),
          selectInput("table_format", tr("Formato de las tablas de resultados"), c("Excel (.xlsx)" = "xlsx", "CSV (.csv)" = "csv"), v("table_format", "xlsx")),
          numericInput("max_min", tr("Analizar solo los primeros ... minutos de cada grabación (0 = toda la grabación)"), v("max_min", 0), min = 0, step = 1)),
      actionButton("go", tr("Analizar"), class = "btn-primary", icon = icon("play"))
    ),
    column(7,
      h4(textOutput("n_files")),
      div(style = "overflow-x: auto;", tableOutput("files_tbl")),
      uiOutput("status"),
      div(style = "overflow-x: auto;", tableOutput("summary_tbl"))
    )
  )
)

server <- function(input, output, session) {
  f0 <- getShinyOption("usv_files"); o0 <- getShinyOption("usv_out")
  rv <- reactiveValues(files = if (length(f0)) normalizePath(f0, winslash = "/") else character(0),
                       out = if (length(o0)) o0 else NA_character_, summary = NULL, msg = NULL, chk = NULL)
  output$main <- renderUI({
    usvtools::usv_language(if (is.null(input$lang)) usvtools::usv_language() else input$lang); rv$lang <- usvtools::usv_language()
    main_ui(function(id, default) { x <- isolate(input[[id]]); if (is.null(x)) default else x })
  })
  # the messages of the format check come from the engine, in its language
  observeEvent(input$lang, { if (length(isolate(rv$files))) { usvtools::usv_language(input$lang); rv$chk <- usvtools::usv_check_format(rv$files) } }, ignoreInit = TRUE)
  review <- function() {
    rv$chk <- if (length(rv$files)) tryCatch(usvtools::usv_check_format(rv$files), error = function(e) NULL) else NULL
    if (!is.null(rv$chk) && any(rv$chk$estado == "convertir"))
      showModal(modalDialog(title = tr("Hay que homogeneizar"),
        tr("{n} de {t} grabaciones no están a 250 kHz.\n\nLos modelos se entrenaron con grabaciones a 250 kHz y solo analizan grabaciones a esa frecuencia, así que hay que homogeneizarlas: se guardan copias a 250 kHz en una subcarpeta \"{d}\" junto a cada original (los originales no se modifican).\n\n¿Homogeneizar ahora?",
           n = sum(rv$chk$estado == "convertir"), t = nrow(rv$chk), d = "copies_250kHz"),
        footer = tagList(modalButton(tr("Después")), actionButton("homog2", tr("Homogeneizar ahora"), class = "btn-primary"))))
  }
  session$onSessionEnded(function() stopApp())
  add <- function(f) {
    f <- f[!is.na(f) & grepl("\\.(wav|flac|aif|aiff|w64|rf64)$", f, ignore.case = TRUE)]
    f <- f[!grepl("/(copies|convertidas)_250kHz/", f)]
    rv$files <- unique(c(rv$files, normalizePath(f, winslash = "/"))); review()
  }
  do_homog <- function() {
    removeModal()
    if (is.null(rv$chk) || !any(rv$chk$estado == "convertir")) { showNotification(tr("No hay grabaciones que homogeneizar")); return() }
    withProgress(message = tr("Homogeneizando..."), value = 0,
                 usvtools::usv_homogenize(rv$files, progress = function(i, n, msg) setProgress(value = i / max(n, 1), message = msg)))
    review()
  }
  observeEvent(input$homog, do_homog()); observeEvent(input$homog2, do_homog())
  output$fmt <- renderUI({
    rv$lang; k <- rv$chk; if (is.null(k)) return(NULL)
    nc <- sum(k$estado == "convertir"); nb <- sum(k$estado == "no_se_puede")
    if (nc + nb == 0) div(class = "text-success", strong(tr("✓ Las {n} grabaciones están a 250 kHz: listas para analizar.", n = nrow(k))))
    else div(class = "text-danger", strong(paste(c(if (nc) tr("⚠ {n} no están a 250 kHz: presione \"Homogeneizar\"", n = nc),
                                                   if (nb) tr("✗ {n} no se pueden analizar (quítelas de la lista)", n = nb)), collapse = " ")))
  })
  observeEvent(input$pick_files, add(choose_files()))
  observeEvent(input$pick_folder, {
    d <- choose_dir(tr("Escoja la carpeta con las grabaciones"))
    if (is.na(d)) return()
    rv$main <- usvtools:::.audio_in(d); rv$sub <- setdiff(usvtools:::.audio_in(d, TRUE), rv$main)
    if (!length(rv$sub) || input$recursive) add(c(rv$main, rv$sub))
    else showModal(modalDialog(tr("Hay {n} grabaciones en las subcarpetas de esa carpeta y {m} en la carpeta misma.\n\n¿Incluir también las de las subcarpetas?", n = length(rv$sub), m = length(rv$main)),
      footer = tagList(actionButton("sub_no", tr("No")), actionButton("sub_yes", tr("Sí, incluirlas"), class = "btn-primary"))))
  })
  observeEvent(input$sub_yes, { removeModal(); add(c(rv$main, rv$sub)) })
  observeEvent(input$sub_no, { removeModal(); if (length(rv$main)) add(rv$main) })
  observeEvent(input$clear, { rv$files <- character(0); rv$summary <- NULL; rv$msg <- NULL; rv$chk <- NULL })
  observeEvent(input$pick_out, { d <- choose_dir(tr("Escoja la carpeta de resultados")); if (!is.na(d)) rv$out <- d })
  output$out_dir <- renderText(if ({ rv$lang; is.na(rv$out) }) tr("(sin escoger)") else rv$out)
  output$n_files <- renderText({ rv$lang; tr("{n} grabaciones", n = length(rv$files)) })
  output$files_tbl <- renderTable({
    rv$lang; if (!length(rv$files)) return(NULL)
    n <- length(rv$files); k <- utils::head(seq_len(n), 15)
    est <- if (is.null(rv$chk)) rep("", n) else c(listo = paste("✓", tr("listo")), convertido = paste("✓", tr("convertido")), convertir = paste("⚠", tr("convertir")),
                                                   no_se_puede = paste("✗", tr("no_se_puede")))[rv$chk$estado]
    hz <- if (is.null(rv$chk)) rep(NA, n) else rv$chk$frecuencia_Hz
    d <- data.frame(basename(rv$files[k]), dirname(rv$files[k]), hz[k] / 1000, unname(est[k]))
    if (n > 15) d[nrow(d) + 1, ] <- list(tr("... y {n} más", n = n - 15), "", NA, "")
    stats::setNames(d, c(tr("Archivo"), tr("Carpeta"), "kHz", tr("Estado")))
  }, striped = TRUE, na = "")

  observeEvent(input$go, {
    if (!length(rv$files)) { showNotification(tr("Escoja primero las grabaciones."), type = "error"); return() }
    if (is.na(rv$out)) { showNotification(tr("Escoja la carpeta donde guardar los resultados."), type = "error"); return() }
    if (!is.null(rv$chk) && any(rv$chk$estado != "listo" & rv$chk$estado != "convertido")) {
      showNotification(tr("Hay grabaciones que no están a 250 kHz: homogeneícelas antes de analizar"), type = "error"); review(); return() }
    rv$summary <- NULL; rv$msg <- NULL
    t0 <- Sys.time()
    res <- withProgress(message = tr("Preparando..."), value = 0, {
      tryCatch(usvtools::usv_detect(rv$files, rv$out, analysis = input$task, bedding = isTRUE(input$bedding),
                                    summary = input$what == "sum", table_format = input$table_format,
                                    max_minutes = if (isTRUE(input$max_min > 0)) input$max_min else NULL,
                                    progress = function(i, n, msg) setProgress(value = i / max(n, 1), message = msg)),
               error = function(e) e)
    })
    if (inherits(res, "error")) {
      rv$msg <- div(class = "alert alert-danger", strong("Error: "), conditionMessage(res)); return()
    }
    mins <- round(as.numeric(difftime(Sys.time(), t0, units = "mins")), 1)
    err <- res$errors
    rv$msg <- div(class = "alert alert-success",
                  strong(tr("Listo: {k} de {n} grabaciones analizadas en {m} min.", k = res$n_ok, n = res$n_files, m = mins)),
                  br(), tr("Resultados en:"), " ", code(rv$out),
                  if (!is.null(res$warning)) div(class = "alert alert-warning", res$warning),
                  if (length(err)) div(class = "text-danger", tr("{n} grabaciones con error (ver la tabla errors):", n = length(err)), " ",
                                       paste(vapply(err, function(e) e$archivo, ""), collapse = ", ")),
                  br(), actionButton("open_out", tr("Abrir la carpeta de resultados"), icon = icon("folder-open")))
    if (!is.null(res$counts)) rv$summary <- usvtools:::.usv_py()$load_table(res$counts)
  })
  observeEvent(input$open_out, {
    if (.Platform$OS.type == "windows") shell.exec(rv$out) else utils::browseURL(rv$out)
  })
  output$status <- renderUI(rv$msg)
  output$summary_tbl <- renderTable(rv$summary, digits = 0, striped = TRUE)
}

shinyApp(ui, server)
