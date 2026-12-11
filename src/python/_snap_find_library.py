"""Let ctypes.util.find_library() find libraries shipped inside the snap.

Python finds libraries through the system's ld.so cache (`ldconfig -p`) or
a compiler/linker. Inside the snap the cache is the base's, which never
lists the snap's own lib directories, and there is no compiler or linker.
On core26 that left e.g. libpcap unfound, so Home Assistant's DHCP
discovery (scapy via aiodhcpwatcher) stopped working. Fall back to
searching LD_LIBRARY_PATH and the snap's lib directories.

Loaded at interpreter start-up by _snap_find_library.pth.
"""

import ctypes.util
import glob
import os
import re

_original_find_library = ctypes.util.find_library


def _is_elf(path):
    try:
        with open(path, "rb") as f:
            return f.read(4) == b"\x7fELF"
    except OSError:
        return False


def _search_snap(name):
    dirs = [d for d in os.environ.get("LD_LIBRARY_PATH", "").split(":") if d]
    snap = os.environ.get("SNAP")
    if snap:
        for pattern in ("usr/lib/*-linux-gnu", "lib/*-linux-gnu", "usr/lib", "lib"):
            dirs += sorted(glob.glob(os.path.join(snap, pattern)))
    wanted = re.compile(r"^lib%s\.so(\.\d+)*$" % re.escape(name))
    seen = set()
    for d in dirs:
        if d in seen:
            continue
        seen.add(d)
        try:
            names = [n for n in os.listdir(d) if wanted.match(n)]
        except OSError:
            continue
        # Prefer the versioned soname (libpcap.so.0.8) over the bare dev
        # symlink (libpcap.so), and the shortest version string.
        names.sort(key=lambda n: (0 if re.search(r"\.so\.\d", n) else 1, len(n)))
        for n in names:
            path = os.path.join(d, n)
            if _is_elf(path):
                return path
    return None


def find_library(name):
    return _original_find_library(name) or _search_snap(name)


if os.environ.get("SNAP"):
    ctypes.util.find_library = find_library
