# PyInstaller spec of SqueakID (Windows and Ubuntu: folder dist/SqueakID; macOS: also dist/SqueakID.app)
import os, re, sys
eng = "." if os.path.exists("usvdetect.py") else os.path.join("..", "usvtools", "inst", "python")
version = re.search(r'^VERSION = "(.+)"', open("usv_gui.py", encoding="utf-8").read(), re.M).group(1)
import importlib.util
ort = ["onnxruntime"] if importlib.util.find_spec("onnxruntime") else []    # Windows installer: graphics cards with DirectML
a = Analysis(["usv_gui.py"], pathex=[eng],
             datas=[(os.path.join(eng, "usvdetect.py"), "."), (os.path.join(eng, "usv_i18n.py"), "."), (os.path.join(eng, "rule_lookup.json"), "."),
                    (os.path.join(eng, "translations.json"), "."), ("icon.png", "."), ("logo.png", "."), ("logo_small.png", "."), ("suwo_lab.png", "."), ("modelos", "modelos")],
             hiddenimports=["usvdetect", "usv_i18n", "scipy.signal", "scipy.ndimage", "soundfile", "openpyxl"] + ort,
             excludes=["torchvision", "matplotlib", "IPython", "jupyter", "notebook", "tensorboard", "torch.utils.tensorboard",
                       "triton", "onnx", "onnxscript"])        # triton: only for compiled PyTorch code; onnx: only to export the networks
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="SqueakID", console=False, icon="icon.png")
coll = COLLECT(exe, a.binaries, a.datas, name="SqueakID")
if sys.platform == "darwin":
    app = BUNDLE(coll, name="SqueakID.app", icon="icon.png", bundle_identifier="cr.ac.ucr.squeakid", version=version,
                 info_plist={"NSHighResolutionCapable": True, "CFBundleLocalizations": ["es", "en", "pt"]})
