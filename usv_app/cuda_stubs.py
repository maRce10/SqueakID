"""NVIDIA Ubuntu package: replace the CUDA libraries that PyTorch links but SqueakID never calls (communication between
cards, sparse matrices with 2:4 structure, shared memory between cards; about 1 GB) by empty libraries with the same
name and symbols, so that the package fits in a GitHub release file (2 GB). Each stub function returns an error code.
Usage (in the build environment, before PyInstaller): python cuda_stubs.py <site-packages>"""
import glob, os, re, shutil, subprocess, sys, tempfile

STUBS = ["nvidia/nccl/lib/libnccl.so.2", "nvidia/cusparselt/lib/libcusparseLt.so.0", "nvidia/nvshmem/lib/libnvshmem_host.so.3"]
# libcufile (GPUDirect storage, 3 MB) is called when PyTorch starts: it stays


def dyn_symbols(lib, defined):
    """{name: (type letter, version or "")} of the dynamic symbols defined (or used) by a library"""
    flag = "--defined-only" if defined else "--undefined-only"
    out = subprocess.run(["nm", "-D", "--with-symbol-versions", flag, lib], capture_output=True, text=True, check=True).stdout
    syms = {}
    for line in out.splitlines():
        p = line.split()
        if len(p) >= 2:
            name, _, ver = p[-1].partition("@"); syms[name] = (p[-2] if len(p) >= 3 else "U", ver.lstrip("@"))
    return syms


def main(site, only=None):
    users = [f for f in glob.glob(os.path.join(site, "torch", "lib", "*.so*")) + glob.glob(os.path.join(site, "nvidia", "*", "lib", "*.so*"))
             if os.path.isfile(f) and not os.path.islink(f)]
    stubs = [os.path.join(site, s) for s in (only or STUBS) if os.path.exists(os.path.join(site, s))]
    needed = set()
    for f in users:
        if f not in stubs: needed |= set(dyn_symbols(f, False))
    for lib in stubs:
        if os.path.getsize(lib) < 1_000_000: print(f"{lib}: already a stub"); continue
        d = dyn_symbols(lib, True); use = sorted(s for s in d if s in needed and re.fullmatch(r"[A-Za-z_]\w*", s))
        code = ["/* stub of " + os.path.basename(lib) + " (cuda_stubs.py) */"]; vers = {}
        for s in use:
            code.append(f"char {s}[64];" if d[s][0] in "BDGRSV" else f"int {s}(void) {{ return 1; }}")
            if d[s][1]: vers.setdefault(d[s][1], []).append(s)                # versioned symbols (e.g. NVSHMEM) keep their version
        soname = re.search(r"SONAME\s+Library soname: \[(.+)\]", subprocess.run(["readelf", "-d", lib], capture_output=True, text=True).stdout)
        soname = soname.group(1) if soname else os.path.basename(lib)
        with tempfile.TemporaryDirectory() as t:
            c = os.path.join(t, "stub.c"); open(c, "w").write("\n".join(code) + "\n"); o = os.path.join(t, "stub.so")
            vs = os.path.join(t, "stub.map"); open(vs, "w").write("".join(f"{v} {{ global: {'; '.join(x)}; }};\n" for v, x in vers.items()))
            subprocess.run(["gcc", "-shared", "-fPIC", "-O1", "-w", f"-Wl,-soname,{soname}"] + ([f"-Wl,--version-script={vs}"] if vers else []) + ["-o", o, c], check=True)
            mb = os.path.getsize(lib) / 1e6; os.remove(lib); shutil.copyfile(o, lib)   # remove first: the file may be a hard link (uv cache)
        print(f"{os.path.relpath(lib, site)}: {mb:.0f} MB -> stub with {len(use)} symbols")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or None)
