"""SqueakID: interfaz (en español, inglés o portugués) para detectar y clasificar vocalizaciones ultrasónicas de 50 kHz de ratas, y contar las de 22 kHz.

Programa de escritorio (tkinter) que aplica los modelos de usvdetect a las grabaciones escogidas.
Se empaqueta para Windows, macOS y Ubuntu con PyInstaller (.github/workflows/build.yml).
Uso de desarrollo: python usv_gui.py [--files a.flac b.flac] [--out carpeta]
Formato: solo se analizan grabaciones a 250 kHz (en las de varios canales se usa el primero). Al agregar grabaciones se
revisa su frecuencia de muestreo; las que no estén a 250 kHz hay que homogeneizarlas (copias a 250 kHz en una subcarpeta
copies_250kHz junto a los originales).
"""
import os, sys, json, textwrap, threading, queue, time, traceback, subprocess, argparse, webbrowser
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_NAME = "SqueakID"
VERSION = "0.8.0"
RELEASE_DATE = "2026-12-11"
AUTHOR = "Marcelo Araya-Salas"
WEBSITE, GITHUB, RESEARCH = "https://marce10.github.io/SqueakID/", "https://github.com/maRce10/SqueakID", "https://marce10.github.io/rat_vocalization_alcohol/"
if getattr(sys, "frozen", False):                       # PyInstaller
    BASE = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
else:
    BASE = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.join(BASE, "..", "usvtools", "inst", "python"))   # development: shared engine
sys.path.insert(0, BASE)
import usv_i18n
from usv_i18n import tr, LANGS
TABLE_FORMATS = {"Excel (.xlsx)": "xlsx", "CSV (.csv)": "csv"}   # menu label -> usvdetect table_format
MODEL_DIR = os.environ.get("USVTOOLS_MODELS") or os.path.join(BASE, "modelos")
AUDIO_EXT = (".wav", ".flac", ".aif", ".aiff", ".w64", ".rf64")   # = usvdetect.AUDIO_EXT
HOMOG_DIR, OLD_HOMOG_DIR = "copies_250kHz", "convertidas_250kHz"      # = usvdetect.HOMOG_DIR, OLD_HOMOG_DIR


def nvidia_unused():
    """True on Linux with the processor-only package (PyTorch without CUDA) on a computer with the NVIDIA driver: the NVIDIA
    package would be much faster"""
    if not sys.platform.startswith("linux"): return False
    import torch, usvdetect
    return torch.version.cuda is None and usvdetect._nvidia_driver()
MARK = {"listo": "✓", "convertido": "✓", "convertir": "⚠", "no_se_puede": "✗"}


class Cancelled(Exception):
    pass


def settings_file():
    if sys.platform.startswith("win"): d = os.environ.get("APPDATA") or os.path.expanduser("~")
    elif sys.platform == "darwin": d = os.path.expanduser("~/Library/Application Support")
    else: d = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(d, APP_NAME, "settings.json")


def saved_lang():
    """language chosen the last time; the first time, the language of the computer"""
    try:
        with open(settings_file(), encoding="utf-8") as fh: lang = json.load(fh)["language"]
        return lang if lang in LANGS else usv_i18n.system_lang()
    except Exception:
        return usv_i18n.system_lang()


def save_lang(lang):
    try:
        os.makedirs(os.path.dirname(settings_file()), exist_ok=True)
        with open(settings_file(), "w", encoding="utf-8") as fh: json.dump({"language": lang}, fh)
    except OSError:
        pass                                                           # the choice is just not remembered


class App(tk.Tk):
    def __init__(self, files=(), out="", lang=None):
        super().__init__()
        usv_i18n.set_lang(lang or saved_lang())
        self.geometry("900x800"); self.minsize(760, 660)
        try: self.icon = tk.PhotoImage(file=os.path.join(BASE, "icon.png")).subsample(8); self.iconphoto(True, self.icon)
        except tk.TclError: pass
        self.files, self.q, self.worker, self.cancel = [], queue.Queue(), None, threading.Event(); self.last_msg = ""
        style = ttk.Style(self)
        if "vista" in style.theme_names(): style.theme_use("vista")
        elif "clam" in style.theme_names(): style.theme_use("clam")
        style.configure("Big.TButton", font=("Segoe UI", 12, "bold"), padding=8)
        style.configure("H.TLabelframe.Label", font=("Segoe UI", 11, "bold"))
        style.configure("Horizontal.TProgressbar", background="#2e7d32")
        style.configure("Big.Horizontal.TProgressbar", background="#2e7d32", thickness=22)
        self.review, self.body = None, None
        self.lang_name = tk.StringVar(value=LANGS[usv_i18n.get_lang()]); self.recursive = tk.BooleanVar(value=False); self.out = tk.StringVar(value=out)
        self.task = tk.StringVar(value="classify50"); self.what = tk.StringVar(value="sum"); self.bedding = tk.BooleanVar(value=False)
        self.use_gpu = tk.BooleanVar(value=True)
        self.hint_shown = False   # NVIDIA package hint, shown in the final dialog once per session
        self.minutes = tk.StringVar(value="0"); self.fmt = tk.StringVar(value=next(iter(TABLE_FORMATS)))
        self.build()
        self.add(files)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def set_language(self, *_):
        lang = {v: k for k, v in LANGS.items()}[self.lang_name.get()]
        if lang == usv_i18n.get_lang() or (self.worker and self.worker.is_alive()): return
        usv_i18n.set_lang(lang); save_lang(lang)
        log, can_open = self.log.get("1.0", "end").rstrip("\n"), str(self.open_btn["state"])
        self.build(); self.refresh_review(ask=False); self.open_btn.config(state=can_open)
        if log: self.write(log)

    def build(self):
        """create the widgets with the texts in the chosen language"""
        if self.body is not None: self.body.destroy()
        self.title(f"{APP_NAME} {VERSION}: " + tr("vocalizaciones ultrasónicas de 50 kHz (detección y subtipos) y de 22 kHz (conteo)"))
        body = self.body = ttk.Frame(self); body.pack(fill="both", expand=True)
        pad = dict(padx=10, pady=5)
        top = ttk.Frame(body); top.pack(fill="x", padx=10, pady=(6, 0))
        self.lang_box = ttk.Combobox(top, textvariable=self.lang_name, values=list(LANGS.values()), state="readonly", width=12)
        self.lang_box.pack(side="right"); self.lang_box.bind("<<ComboboxSelected>>", self.set_language)
        ttk.Label(top, text="Idioma / Language / Língua").pack(side="right", padx=6)
        try: self.small_logo = tk.PhotoImage(file=os.path.join(BASE, "logo_small.png")); ttk.Label(top, image=self.small_logo).pack(side="left", padx=(2, 16))
        except tk.TclError: pass
        self.about_btn = ttk.Button(top, text=tr("Acerca de SqueakID"), command=self.about); self.about_btn.pack(side="left")

        # 1. recordings
        f1 = ttk.LabelFrame(body, text=tr("1. Grabaciones (wav, flac o aiff)"), style="H.TLabelframe"); f1.pack(fill="both", expand=True, **pad)
        bar = ttk.Frame(f1); bar.pack(fill="x", padx=6, pady=4)
        ttk.Button(bar, text=tr("Agregar archivos..."), command=self.add_files).pack(side="left")
        ttk.Button(bar, text=tr("Agregar carpeta..."), command=self.add_folder).pack(side="left", padx=6)
        ttk.Checkbutton(bar, text=tr("incluir subcarpetas"), variable=self.recursive).pack(side="left", padx=6)
        ttk.Button(bar, text=tr("Quitar todas"), command=self.clear).pack(side="right")
        ttk.Button(bar, text=tr("Quitar seleccionadas"), command=self.remove_sel).pack(side="right", padx=6)
        lf = ttk.Frame(f1); lf.pack(fill="both", expand=True, padx=6, pady=(0, 4))
        self.lb = tk.Listbox(lf, selectmode="extended", height=6, activestyle="none")
        sb = ttk.Scrollbar(lf, command=self.lb.yview); self.lb.config(yscrollcommand=sb.set)
        self.lb.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
        self.n_lbl = ttk.Label(bar, text=tr("{n} grabaciones", n=0)); self.n_lbl.pack(side="left", padx=(16, 0))
        # format of the recordings
        lf.pack_forget(); ff = ttk.Frame(f1); ff.pack(side="bottom", fill="x", padx=6, pady=(0, 6)); lf.pack(fill="both", expand=True, padx=6, pady=(0, 4))
        self.fmt_lbl = tk.Label(ff, text=tr("Agregue las grabaciones: su formato se revisa al agregarlas."), anchor="w", justify="left", font=("Segoe UI", 10, "bold"))
        self.fmt_lbl.pack(fill="x")
        fr = ttk.Frame(ff); fr.pack(fill="x", pady=(2, 0))
        note = ttk.Label(fr, text=tr("Se aceptan grabaciones de 150 kHz o más; las que no estén a 250 kHz se convierten con este botón. Con varios canales se analiza el primero."), wraplength=560, justify="left")
        self.homog_btn = ttk.Button(fr, text=tr("Homogeneizar (convertir a 250 kHz)"), command=self.start_homogenize, state="disabled")
        self.homog_btn.pack(side="right"); note.pack(side="left", fill="x", expand=True)

        # 2. output
        f2 = ttk.LabelFrame(body, text=tr("2. Carpeta donde guardar los resultados"), style="H.TLabelframe"); f2.pack(fill="x", **pad)
        ttk.Entry(f2, textvariable=self.out).pack(side="left", fill="x", expand=True, padx=6, pady=6)
        ttk.Button(f2, text=tr("Escoger..."), command=self.pick_out).pack(side="right", padx=6)

        # 3. options
        f3 = ttk.LabelFrame(body, text=tr("3. Opciones"), style="H.TLabelframe"); f3.pack(fill="x", **pad)
        row1 = ttk.Frame(f3); row1.pack(fill="x", padx=6, pady=(4, 2))
        c1 = ttk.Frame(row1); c1.pack(side="left", anchor="n")
        ttk.Label(c1, text=tr("Análisis")).pack(anchor="w")
        for txt, val in (("Contar VUS de 50 kHz (rápido)", "count50"), ("Contar VUS de 22 kHz (rápido)", "count22"),
                         ("Contar VUS de 50 y de 22 kHz (rápido)", "count50_22"), ("Clasificar VUS de 50 kHz en subtipos", "classify50"),
                         ("Clasificar VUS de 50 kHz en subtipos y contar VUS de 22 kHz", "classify50_count22")):
            ttk.Radiobutton(c1, text=tr(txt), value=val, variable=self.task, command=self.sync).pack(anchor="w")
        ttk.Checkbutton(c1, text=tr("Las grabaciones tienen burucha"), variable=self.bedding, command=self.sync).pack(anchor="w", pady=(6, 0))
        self.bed_lbl = ttk.Label(c1, text="", foreground="#b26a00", wraplength=420, justify="left"); self.bed_lbl.pack(anchor="w")
        c3 = ttk.Frame(row1); c3.pack(side="left", padx=(40, 0), anchor="n")
        ttk.Label(c3, text=tr("Resultados")).pack(anchor="w")
        ttk.Radiobutton(c3, text=tr("Solo las anotaciones (tablas de selección de Raven)"), value="ann", variable=self.what).pack(anchor="w")
        ttk.Radiobutton(c3, text=textwrap.fill(tr("Anotaciones y resumen por grabación (VUS por minuto y, si se clasifica, por subtipo)"), 50), value="sum", variable=self.what).pack(anchor="w")
        c4 = ttk.Frame(c3); c4.pack(anchor="w", pady=(8, 0))
        ttk.Label(c4, text=tr("Formato de las tablas de resultados")).pack(side="left", padx=(0, 6))
        self.fmt_box = ttk.Combobox(c4, textvariable=self.fmt, values=list(TABLE_FORMATS), state="readonly", width=16); self.fmt_box.pack(side="left")
        r = ttk.Frame(c3); r.pack(anchor="w", pady=(8, 0))
        ttk.Label(r, text=tr("Analizar solo los primeros ")).pack(side="left")
        ttk.Spinbox(r, from_=0, to=600, width=5, textvariable=self.minutes).pack(side="left")
        ttk.Label(r, text=tr(" minutos (0 = toda la grabación)")).pack(side="left")
        ttk.Checkbutton(c3, text=textwrap.fill(tr("Usar la tarjeta gráfica si hay una y es más rápida que el procesador"), 50), variable=self.use_gpu).pack(anchor="w", pady=(8, 0))

        # run / progress
        f4 = ttk.Frame(body); f4.pack(fill="x", **pad)
        self.go_btn = ttk.Button(f4, text=tr("Analizar"), style="Big.TButton", command=self.start); self.go_btn.pack(side="left")
        self.cancel_btn = ttk.Button(f4, text=tr("Cancelar"), command=self.do_cancel, state="disabled"); self.cancel_btn.pack(side="left", padx=8)
        self.open_btn = ttk.Button(f4, text=tr("Abrir la carpeta de resultados"), command=self.open_out, state="disabled"); self.open_btn.pack(side="right")
        pbf = ttk.Frame(body); pbf.pack(fill="x", padx=10)
        self.pb = ttk.Progressbar(pbf, mode="determinate", maximum=100, style="Big.Horizontal.TProgressbar"); self.pb.pack(side="left", fill="x", expand=True)
        self.pct = ttk.Label(pbf, text="", width=6, anchor="e", font=("Segoe UI", 11, "bold")); self.pct.pack(side="right", padx=(8, 0))
        self.status = ttk.Label(body, text=tr("Listo para analizar.")); self.status.pack(anchor="w", padx=10, pady=(2, 0))
        self.log = tk.Text(body, height=6 if self.winfo_screenheight() > 900 else 3, state="disabled", wrap="word", font=("Consolas", 9)); self.log.pack(fill="both", expand=False, padx=10, pady=(4, 10))
        # everything below the list is packed from the bottom up, so that in small screens only the list of recordings shrinks
        rest = body.pack_slaves()[2:]; f1.pack_forget()
        for w in reversed(rest):
            o = w.pack_info(); o.pop("in"); w.pack_forget(); w.pack(**{**o, "side": "bottom"})
        f1.pack(fill="both", expand=True, **pad)
        self.sync(); self.fit()

    def about(self):
        """window with the version, date, author, links and how to cite the program"""
        w = self.about_win = tk.Toplevel(self); w.title(tr("Acerca de SqueakID")); w.resizable(False, False); w.transient(self)
        head = tk.Frame(w, bg="white"); head.pack(fill="x"); self.logos = []
        for k, name in enumerate(("logo.png", "suwo_lab.png")):           # the program and the lab
            try: self.logos.append(tk.PhotoImage(file=os.path.join(BASE, name)))
            except tk.TclError: continue
            tk.Label(head, image=self.logos[-1], bg="white").grid(row=0, column=k, padx=10, pady=8); head.columnconfigure(k, weight=1)
        f = ttk.Frame(w, padding=18); f.pack(fill="both", expand=True)
        ttk.Label(f, text=f"{APP_NAME}, " + tr("versión") + f" {VERSION} ({RELEASE_DATE})", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        par = lambda txt, **k: ttk.Label(f, text=txt, wraplength=480, justify="left", **k)
        bold = ("Segoe UI", 10, "bold")
        par(tr("Detecta, cuenta y clasifica vocalizaciones ultrasónicas de ratas: las de 50 kHz (con sus subtipos) y las de 22 kHz (conteo).")).pack(anchor="w", pady=(12, 0))
        par(tr("Autor"), font=bold).pack(anchor="w", pady=(12, 0))
        par(AUTHOR + "\n" + tr("Centro de Investigación en Neurociencias, Universidad de Costa Rica")).pack(anchor="w")
        par(tr("Enlaces"), font=bold).pack(anchor="w", pady=(12, 0))
        g = ttk.Frame(f); g.pack(anchor="w")
        for i, (name, url) in enumerate([(tr("Sitio web y manual"), WEBSITE), (tr("Código en GitHub"), GITHUB), (tr("Versiones e instaladores"), GITHUB + "/releases"),
                                         (tr("Informar de un problema"), GITHUB + "/issues"), (tr("Desarrollo de los modelos"), RESEARCH)]):
            ttk.Label(g, text=name + ":").grid(row=i, column=0, sticky="w", padx=(0, 10))
            l = tk.Label(g, text=url, fg="#1565c0", cursor="hand2", font=("Segoe UI", 10, "underline"), bg=ttk.Style(self).lookup("TFrame", "background") or self["bg"])
            l.grid(row=i, column=1, sticky="w"); l.bind("<Button-1>", lambda e, u=url: webbrowser.open(u))
        par(tr("Cómo citar"), font=bold).pack(anchor="w", pady=(12, 0))
        cite = f"Araya-Salas, M. ({RELEASE_DATE[:4]}). SqueakID ({tr('versión')} {VERSION}). {WEBSITE}"
        par(cite).pack(anchor="w")
        b = ttk.Frame(f); b.pack(fill="x", pady=(16, 0))
        def copy(): self.clipboard_clear(); self.clipboard_append(cite); cp.config(text=tr("Copiada"))
        cp = ttk.Button(b, text=tr("Copiar la cita"), command=copy); cp.pack(side="left")
        ttk.Button(b, text=tr("Cerrar"), command=w.destroy).pack(side="right")
        w.bind("<Escape>", lambda e: w.destroy()); w.update_idletasks()
        w.geometry(f"+{max(0, self.winfo_rootx() + (self.winfo_width() - w.winfo_reqwidth()) // 2)}+{max(0, self.winfo_rooty() + 60)}")
        w.focus_set()

    def fit(self):
        """window large enough for the texts in this language and with the fonts of this computer, within the screen"""
        self.update_idletasks()
        w = min(max(900, self.winfo_reqwidth()), self.winfo_screenwidth() - 20); h = min(max(800, self.winfo_reqheight()), self.winfo_screenheight() - 90)
        self.geometry(f"{w}x{h}"); self.minsize(min(self.winfo_reqwidth(), w), min(660, h))

    def sync(self):
        self.bed_lbl.config(text=(tr("⚠ Precaución: el contador de VUS de 22 kHz tiene un desempeño pobre en grabaciones con burucha (solo se validó sin burucha).") if self.bedding.get() and "22" in self.task.get() else ""))

    # ---- file list
    def add(self, paths, review=True):
        new = [os.path.normpath(p) for p in paths if p.lower().endswith(AUDIO_EXT) and os.path.normpath(p) not in self.files]
        self.files += new
        if review: self.refresh_review(ask=bool(new))
        else: self.show_list()

    def add_files(self):
        self.add(filedialog.askopenfilenames(title=tr("Escoja las grabaciones"),
                                             filetypes=[("Audio (wav, flac, aiff)", "*.wav *.flac *.aif *.aiff *.w64 *.rf64 *.WAV *.FLAC *.AIF *.AIFF"), (tr("Todos"), "*.*")]))

    def add_folder(self):
        d = filedialog.askdirectory(title=tr("Escoja la carpeta con las grabaciones"), mustexist=True)
        if not d: return
        ps, sub = [], []                                           # recordings in the folder itself and in its sub-folders
        for r, ds, fs in os.walk(d):
            ds[:] = sorted(x for x in ds if x not in (HOMOG_DIR, OLD_HOMOG_DIR))      # copies made by "Homogeneizar" are found from their originals
            (ps if r == d else sub).extend(os.path.join(r, f) for f in sorted(fs) if f.lower().endswith(AUDIO_EXT))
        if sub:
            if self.recursive.get() or messagebox.askyesno(APP_NAME, tr("Hay {n} grabaciones en las subcarpetas de esa carpeta y {m} en la carpeta misma.\n\n¿Incluir también las de las subcarpetas?", n=len(sub), m=len(ps))): ps += sub
            elif not ps: return
        if not ps: messagebox.showwarning(APP_NAME, tr("No hay archivos de audio (wav, flac, aiff) en esa carpeta.")); return
        self.add(ps)

    def remove_sel(self):
        for i in reversed(self.lb.curselection()): del self.files[i]
        self.refresh_review(ask=False)

    def clear(self):
        self.files = []; self.refresh_review(ask=False)

    def show_list(self):
        self.lb.delete(0, "end")
        st = {} if self.review is None else dict(zip(self.review.original, self.review.itertuples()))
        for i, p in enumerate(self.files):
            r = st.get(p)
            if r is None: self.lb.insert("end", p); continue
            extra = {"listo": f"   ({r.motivo})" if r.motivo else "", "convertido": "   " + tr("(se analiza la copia a 250 kHz)"), "convertir": "   " + tr("({m}: hay que homogeneizar)", m=r.motivo),
                     "no_se_puede": "   " + tr("(NO se puede analizar: {m})", m=r.motivo)}[r.estado]
            self.lb.insert("end", f"{MARK[r.estado]} {p}{extra}")
            self.lb.itemconfig(i, foreground={"convertir": "#b26a00", "no_se_puede": "#c62828"}.get(r.estado, "black"))
        self.n_lbl.config(text=tr("{n} grabaciones", n=len(self.files)))

    def pick_out(self):
        d = filedialog.askdirectory(title=tr("Escoja la carpeta de resultados"))
        if d: self.out.set(os.path.normpath(d))

    def write(self, msg):
        self.log.config(state="normal"); self.log.insert("end", msg + "\n"); self.log.see("end"); self.log.config(state="disabled")

    # ---- format of the recordings
    def channel_arg(self):
        return 1          # recordings with several channels: the first channel is analyzed

    def refresh_review(self, ask=True):
        """review sampling rate / channels of the listed recordings and show what has to be done"""
        if not self.files:
            self.review = None; self.show_list(); self.homog_btn.config(state="disabled")
            self.fmt_lbl.config(text=tr("Agregue las grabaciones: su formato se revisa al agregarlas."), fg="black"); return
        self.status.config(text=tr("Revisando el formato de las grabaciones...")); self.update_idletasks()
        import usvdetect
        self.review = usvdetect.check_files(self.files, self.channel_arg()); self.show_list()
        n = self.review.estado.value_counts(); n_conv, n_bad = int(n.get("convertir", 0)), int(n.get("no_se_puede", 0))
        n_ok = len(self.files) - n_conv - n_bad
        if n_conv == 0 and n_bad == 0:
            self.fmt_lbl.config(text=tr("✓ Las {n} grabaciones están a 250 kHz: listas para analizar.", n=n_ok), fg="#2e7d32")
        else:
            parts = []
            if n_conv: parts.append(tr("⚠ {n} no están a 250 kHz: presione \"Homogeneizar\"", n=n_conv))
            if n_bad: parts.append(tr("✗ {n} no se pueden analizar (quítelas de la lista)", n=n_bad))
            self.fmt_lbl.config(text="; ".join(parts) + ".  " + tr("{n} listas.", n=n_ok), fg="#c62828")
        self.homog_btn.config(state="normal" if n_conv else "disabled"); self.status.config(text=tr("Listo."))
        if not ask: return
        for r in self.review.itertuples():
            if r.estado != "listo" or r.motivo: self.write(f"{MARK[r.estado]} {os.path.basename(r.original)}: {r.motivo or tr(r.estado)}")
        if n_bad:
            bad = self.review[self.review.estado == "no_se_puede"]
            lst = "\n".join(f"  {os.path.basename(r.original)}: {r.motivo}" for r in bad.head(10).itertuples()) + ("\n  ..." if len(bad) > 10 else "")
            if messagebox.askyesno(APP_NAME, tr("{n} grabaciones no se pueden analizar:\n{l}\n\n¿Quitarlas de la lista?", n=n_bad, l=lst)):
                self.files = [f for f in self.files if f not in set(bad.original)]; self.refresh_review(ask=False)
        if n_conv and messagebox.askyesno(APP_NAME,
                tr("{n} de {t} grabaciones no están a 250 kHz.\n\nLos modelos se entrenaron con grabaciones a 250 kHz y solo analizan grabaciones a esa frecuencia, así que hay que homogeneizarlas: se guardan copias a 250 kHz en una subcarpeta \"{d}\" junto a cada original (los originales no se modifican).\n\n¿Homogeneizar ahora?",
                   n=n_conv, t=len(self.files), d=HOMOG_DIR)):
            self.start_homogenize()

    def start_homogenize(self):
        if self.review is None or not (self.review.estado == "convertir").any(): return
        self.cancel.clear(); self.lang_box.config(state="disabled"); self.go_btn.config(state="disabled"); self.homog_btn.config(state="disabled"); self.cancel_btn.config(state="normal")
        self.pb["value"] = 0; self.t0 = time.time()
        self.worker = threading.Thread(target=self.run_worker, args=(dict(files=list(self.files), channel=self.channel_arg()), "homogenize"), daemon=True)
        self.worker.start(); self.after(200, self.poll)

    # ---- analysis (worker thread)
    def start(self):
        if not self.files: messagebox.showerror(APP_NAME, tr("Escoja primero las grabaciones.")); return
        self.refresh_review(ask=False)
        n_conv = int((self.review.estado == "convertir").sum()); n_bad = int((self.review.estado == "no_se_puede").sum())
        if n_bad:
            messagebox.showerror(APP_NAME, tr("{n} grabaciones no se pueden analizar (marcadas con ✗). Quítelas de la lista antes de analizar.", n=n_bad)); return
        if n_conv:
            if messagebox.askyesno(APP_NAME, tr("{n} grabaciones no están a 250 kHz (marcadas con ⚠). No se puede analizar hasta homogeneizarlas.\n\n¿Homogeneizar ahora?", n=n_conv)): self.start_homogenize()
            return
        out = self.out.get().strip()
        if not out: messagebox.showerror(APP_NAME, tr("Escoja la carpeta donde guardar los resultados.")); return
        try: mins = float(self.minutes.get().replace(",", ".") or 0)
        except ValueError: messagebox.showerror(APP_NAME, tr("El número de minutos no es válido.")); return
        self.cancel.clear(); self.lang_box.config(state="disabled"); self.go_btn.config(state="disabled"); self.cancel_btn.config(state="normal"); self.open_btn.config(state="disabled")
        self.pb["value"] = 0; self.t0 = time.time()
        todo = {}                                           # analyzed file -> original (an original and its copy both listed -> once)
        for an, orig in zip(self.review.analizar, self.review.original):
            if an not in todo or todo[an] == an: todo[an] = orig     # prefer the original's name over the copy's
        bedding = bool(self.bedding.get())
        if bedding and "22" in self.task.get():
            if not messagebox.askokcancel(APP_NAME, tr("PRECAUCIÓN\n\nEl desempeño del contador de VUS de 22 kHz en grabaciones con burucha es pobre: solo se validó en grabaciones sin burucha (F1 = 0.85). Con burucha encontró muy pocas de las llamadas anotadas (F1 = 0.27), así que esos conteos no son confiables y hay que revisar las detecciones en Raven.\n\n¿Analizar de todos modos?"), icon="warning"): return self.reset_buttons()
            self.write(tr("PRECAUCIÓN: conteo de VUS de 22 kHz en grabaciones con burucha; el desempeño del contador es pobre con burucha."))
        if len(todo) < len(self.review): self.write(tr("{n} grabaciones repetidas (un original y su copia a 250 kHz): se analizan una sola vez.", n=len(self.review) - len(todo)))
        args = dict(files=list(todo), originals=list(todo.values()), out_dir=out, summary=self.what.get() == "sum", analysis=self.task.get(), bedding=bedding, n_models=1, table_format=TABLE_FORMATS[self.fmt.get()], max_seconds=mins * 60 if mins > 0 else None,
                    channel=1, device="auto" if self.use_gpu.get() else "cpu")
        self.worker = threading.Thread(target=self.run_worker, args=(args, "analyze"), daemon=True); self.worker.start()
        self.after(200, self.poll)

    def reset_buttons(self):
        self.lang_box.config(state="readonly"); self.go_btn.config(state="normal"); self.cancel_btn.config(state="disabled")

    def run_worker(self, args, job="analyze"):
        def progress(i, n, msg):
            if self.cancel.is_set(): raise Cancelled()
            self.q.put(("progress", i / max(n, 1), msg))
        try:
            self.q.put(("progress", 0, tr("Cargando el motor de análisis...")))
            import usvdetect
            if job == "homogenize":
                t = usvdetect.homogenize(progress=progress, **args); self.q.put(("homogenized", t))
            else:
                res = usvdetect.analyze(model_dir=MODEL_DIR, progress=progress, **args); self.q.put(("done", res))
        except Cancelled:
            self.q.put(("cancelled",))
        except Exception as e:
            self.q.put(("error", f"{e}\n\n{traceback.format_exc()}"))

    def poll(self):
        try:
            while True:
                m = self.q.get_nowait()
                if m[0] == "progress":
                    fr = max(0.0, min(1.0, m[1])); self.pb["value"] = 100 * fr; self.pct.config(text=f"{100 * fr:.0f} %")
                    el = time.time() - self.t0; eta = ""
                    if fr > 0.02 and el > 10:
                        rest = el * (1 - fr) / fr
                        eta = "   " + (tr("(faltan unos {t} min)", t=round(rest / 60)) if rest >= 90 else tr("(faltan unos {t} s)", t=round(max(rest, 1))))
                    self.status.config(text=m[2] + eta)
                    if ":" in m[2] and m[2] != self.last_msg: self.last_msg = m[2]; self.write(m[2])
                else:
                    self.finish(m); return
        except queue.Empty:
            pass
        self.after(200, self.poll)

    def finish(self, m):
        self.lang_box.config(state="readonly"); self.go_btn.config(state="normal"); self.cancel_btn.config(state="disabled")
        if m[0] in ("done", "homogenized"): self.pct.config(text="100 %")
        mins = (time.time() - self.t0) / 60
        if m[0] == "done":
            r = m[1]; self.pb["value"] = 100; self.open_btn.config(state="normal")
            what = {"count50": tr("conteo de VUS de 50 kHz"), "count22": tr("conteo de VUS de 22 kHz"), "count50_22": tr("conteo de VUS de 50 y 22 kHz"),
                    "classify50": tr("clasificación de VUS de 50 kHz"), "classify50_count22": tr("clasificación de VUS de 50 kHz y conteo de VUS de 22 kHz")}[r["analysis"]]
            txt = tr("Listo: {k} de {n} grabaciones analizadas en {m} min ({d}, {w}).", k=r["n_ok"], n=r["n_files"], m=f"{mins:.1f}", d=self.device_text(r["device"]), w=what)
            self.status.config(text=txt); self.write(txt)
            if r["device"] == "cpu" and self.use_gpu.get() and nvidia_unused():
                hint = tr("Esta computadora tiene una tarjeta gráfica NVIDIA, pero este paquete de SqueakID usa solo el procesador. Con el paquete para NVIDIA (SqueakID_ubuntu_amd64_nvidia.deb, en marce10.github.io/SqueakID) el análisis es más de 10 veces más rápido."); self.write(hint)
                if not self.hint_shown: txt += "\n\n" + hint; self.hint_shown = True
            if r["errors"]:
                self.write(tr("{n} grabaciones con error (ver la tabla errors):", n=len(r["errors"])))
                for e in r["errors"]: self.write(f"  {e['archivo']}: {e['error']}")
            if r.get("warning"):
                self.write(r["warning"]); messagebox.showwarning(APP_NAME, txt + "\n\n" + tr("Resultados en:") + f"\n{self.out.get()}\n\n" + r["warning"])
            else:
                messagebox.showinfo(APP_NAME, txt + "\n\n" + tr("Resultados en:") + f"\n{self.out.get()}")
        elif m[0] == "homogenized":
            self.pb["value"] = 100; self.refresh_review(ask=False)
            t = self.review; n_conv = int((t.estado == "convertir").sum())
            txt = tr("Listo: grabaciones homogeneizadas en {m} min.", m=f"{mins:.1f}") + " " + (
                tr("Todas están listas para analizar.") if n_conv == 0 else tr("{n} no se pudieron convertir (ver el registro abajo).", n=n_conv))
            self.status.config(text=txt); self.write(txt + " " + tr("Las copias están en las subcarpetas \"{d}\" (detalle en conversion.csv).", d=HOMOG_DIR))
            low = t[(t.estado == "convertido") & (t.frecuencia_Hz < 230000)]
            if len(low): self.write(tr("Atención: {n} grabaciones tenían menos de 230 kHz; sus copias no tienen sonido por encima de la mitad de la frecuencia original y se pueden perder llamadas muy agudas.", n=len(low)))
            messagebox.showinfo(APP_NAME, txt)
        elif m[0] == "cancelled":
            self.homog_btn.config(state="normal" if self.review is not None and (self.review.estado == "convertir").any() else "disabled")
            self.status.config(text=tr("Cancelado.")); self.write(tr("Cancelado (las grabaciones ya terminadas quedaron guardadas)."))
        else:
            self.status.config(text="Error."); self.write(m[1]); messagebox.showerror(APP_NAME, m[1].split("\n")[0])

    def device_text(self, d):
        return {"cuda": tr("tarjeta gráfica NVIDIA"), "directml": tr("tarjeta gráfica"), "cpu": tr("procesador")}.get(d, d)

    def do_cancel(self):
        self.cancel.set(); self.status.config(text=tr("Cancelando al terminar la grabación actual..."))

    def open_out(self):
        d = self.out.get()
        if sys.platform.startswith("win"): os.startfile(d)
        elif sys.platform == "darwin": subprocess.Popen(["open", d])
        else: subprocess.Popen(["xdg-open", d])

    def on_close(self):
        if self.worker and self.worker.is_alive():
            if not messagebox.askyesno(APP_NAME, tr("Hay un análisis en curso. ¿Desea salir de todas formas?")): return
        self.destroy()


def onnx_selftest(usvdetect, f):
    """graphics cards. NVIDIA Ubuntu package (PyTorch for CUDA): reports it. Installers with ONNX Runtime (Windows, DirectML): the ONNX
    networks give the same output as PyTorch (both on the processor, so it can be checked on computers without a card)"""
    import importlib.util, torch
    if importlib.util.find_spec("onnxruntime") is None:
        return "graphics card: " + (f"NVIDIA with PyTorch {torch.__version__} for CUDA {torch.version.cuda} (card found: {torch.cuda.is_available()})"
                                    if torch.version.cuda else f"processor only in this installer (NVIDIA package hint: {nvidia_unused()})")
    import onnxruntime as ort
    x = usvdetect._read(f)
    for cls, kw in ((usvdetect.Detector, dict(n_models=1)), (usvdetect.CallDetector, dict(call_type="50", bedding=True)), (usvdetect.CallDetector, dict(call_type="22"))):
        a, b = cls(MODEL_DIR, device="cpu", **kw), cls(MODEL_DIR, device="onnx-cpu", **kw)
        if b.device != "onnx-cpu": raise RuntimeError(f"{cls.__name__}: ONNX networks not used")
        s = a.spectrogram(x); s[a.out_rows] = 0
        pa, pb = (d.frame_probs(s) if cls is usvdetect.Detector else d.call_probs(s) for d in (a, b))
        if abs(pa - pb).max() > 1e-3: raise RuntimeError(f"{cls.__name__}: ONNX and PyTorch differ by {abs(pa - pb).max():.2g}")
    return f"graphics card: ONNX networks ok (same output as PyTorch); ONNX Runtime {ort.__version__} {ort.get_available_providers()}, card used: {usvdetect.CallDetector(MODEL_DIR).device}"


def selftest(report):
    """used by the build (GitHub Actions): load the engine and all models and analyze a short synthetic recording
    with both analyses; writes OK or the error to `report` (the program has no console)."""
    import tempfile, numpy as np, pandas as pd, soundfile as sf
    try:
        import usvdetect
        d = tempfile.mkdtemp(); f = os.path.join(d, "prueba.wav")
        sf.write(f, (0.01 * np.random.default_rng(0).standard_normal(250000 * 3)).astype("float32"), 250000)
        out = []
        for lang in LANGS:                                               # the window opens in every language
            app = App(lang=lang); app.update(); app.about(); app.update(); t = app.go_btn["text"]; app.destroy(); out.append(f"window {lang}: ok ({t})")
        summ = "summary_50_and_22kHz"
        for lang in ("en", "pt"):                                        # the results files are in English in every language
            usv_i18n.set_lang(lang); r = usvdetect.analyze([f], os.path.join(d, lang), MODEL_DIR, analysis="count50_22", bedding=True, device="cpu")
            if not os.path.exists(os.path.join(d, lang, summ + ".xlsx")): raise RuntimeError(f"{lang}: no {summ}.xlsx {os.listdir(os.path.join(d, lang))}")
        usv_i18n.set_lang("es")
        for an in ("count50_22", "classify50_count22"):
            o = os.path.join(d, an)
            r = usvdetect.analyze([f], o, MODEL_DIR, analysis=an, bedding=True, device="cpu")
            if r["errors"] or r["n_ok"] != 1: raise RuntimeError(f"{an}: {r['errors']}")
            for tab in ("prueba.Table.1.selections.txt", "summary_50_and_22kHz.xlsx", "call_counts_22kHz.xlsx", "WARNING_22kHz.txt"):
                if not os.path.exists(os.path.join(o, tab)): raise RuntimeError(f"{an}: no {tab}")
            if os.path.exists(os.path.join(o, "prueba.22kHz.Table.1.selections.txt")): raise RuntimeError(f"{an}: the 22-kHz calls should be in the same table")
            h = list(usvdetect.load_table(os.path.join(o, "summary_50_and_22kHz.xlsx")).columns)
            if h != ["file", "USVs_50kHz", "USVs_22kHz", "minutes", "USVs_50kHz_per_minute", "USVs_22kHz_per_minute", "path"]: raise RuntimeError(f"{an}: {h}")
            h = open(os.path.join(o, "prueba.Table.1.selections.txt"), encoding="utf-8").readline().rstrip("\n").split("\t")
            if not {"Begin File", "Begin Path", "call_type"} <= set(h): raise RuntimeError(f"{an}: columns {h}")
            out.append(f"{an}: ok, " + ", ".join(f"{s['call_type']} kHz {s['n_model_sets']} model set(s)" for s in r["stages"]))
        c50 = pd.DataFrame({"start": [1.0, 3.0], "end": [1.1, 3.1], "subtype": ["flat", "trill"], "sequence": ["flat", "trill"], "confidence": [0.9, 0.8]})
        t = usvdetect.join_raven_tables(usvdetect.raven_table(c50, True, "50", f), usvdetect.raven_table(pd.DataFrame({"start": [2.0], "end": [2.5]}), False, "22", f))
        if list(t.call_type) != ["50 kHz", "22 kHz", "50 kHz"] or list(t.Selection) != [1, 2, 3] or set(t["Begin File"]) != {"prueba.wav"} or set(t["Begin Path"]) != {os.path.abspath(f)}:
            raise RuntimeError("joined table: " + t.to_string())
        det = usvdetect.CallDetector(MODEL_DIR, device="cpu")            # false-positive filter (recordings without bedding)
        if det.verifier is None: raise RuntimeError("no false-positive filter in detector_liviano.json")
        rg = np.random.default_rng(1); T = 5000; pr = rg.random((3, T)).astype("float32"); S = rg.integers(0, 255, (usvdetect.NF, T)).astype("uint8")
        kept = det.verify(pr, S, pd.DataFrame({"start": [0.5, 1.0, 2.0], "end": [0.53, 1.05, 2.02]}))
        out.append(f"false-positive filter: ok ({len(kept)} of 3 synthetic detections kept)")
        out.append(onnx_selftest(usvdetect, f))
        open(report, "w", encoding="utf-8").write("OK\n" + "\n".join(out) + "\n"); return 0
    except Exception:
        open(report, "w", encoding="utf-8").write("ERROR\n" + traceback.format_exc()); return 1


if __name__ == "__main__":
    import multiprocessing; multiprocessing.freeze_support()
    if "--selftest" in sys.argv: sys.exit(selftest(sys.argv[sys.argv.index("--selftest") + 1]))
    ap = argparse.ArgumentParser(); ap.add_argument("--files", nargs="*", default=[]); ap.add_argument("--out", default=""); ap.add_argument("--lang", default=None, choices=list(LANGS))
    ap.add_argument("--analysis", default="", choices=["", "count50", "count22", "count50_22", "classify50", "classify50_count22"]); ap.add_argument("--bedding", action="store_true"); ap.add_argument("--minutes", default="0"); ap.add_argument("--autorun", action="store_true"); ap.add_argument("--format", default="xlsx", choices=["xlsx", "csv"])
    a = ap.parse_args()
    app = App(a.files, a.out, a.lang)
    if a.analysis: app.task.set(a.analysis)
    if a.bedding: app.bedding.set(True)
    app.fmt.set({v: k for k, v in TABLE_FORMATS.items()}[a.format])
    app.sync()
    app.minutes.set(a.minutes)
    if a.autorun: app.after(1500, app.start)
    app.mainloop()
