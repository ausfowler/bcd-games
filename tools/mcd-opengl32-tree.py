#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Mobile Claw Deck (MCD), a fork of BCD (https://github.com/thebcd69/bcd-games) by ausfowler.
# Includes work from BCD by thebcd69.
"""Is BCD's round-707 patch the only change to Wine's dlls/opengl32? (MCD, 2026-12-03, BCD 0.1.724.)

tools/build-wine-extra-dlls.sh builds opengl32-optin.dll only from a dlls/opengl32 the Wine pin left as it is. BCD 0.1.724 applies
tools/patch-wine-gl-null-sync.py to dlls/opengl32/unix_private.h earlier in the same build (for ntdll-unix, the unix side), so a
build from an empty cache found the tree changed, shipped no opengl32-optin.dll, and "Verify the opt-in DLLs" failed it (MCD build
#50, 2026-12-04). The script then puts the pinned header back for that one DLL and applies the patch again after it.

    mcd-opengl32-tree.py WINE-DIR    exit 0: the only change under dlls/opengl32 is that patch, exactly; exit 1: anything else
"""
from pathlib import Path
import importlib.util
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def only_null_sync(wine):
    changed = subprocess.run(['git', '-C', str(wine), 'diff', '--name-only', '--', 'dlls/opengl32'],
                             capture_output=True, text=True, check=True).stdout.split()
    untracked = subprocess.run(['git', '-C', str(wine), 'ls-files', '--others', '--exclude-standard', '--', 'dlls/opengl32'],
                               capture_output=True, text=True, check=True).stdout.split()
    spec = importlib.util.spec_from_file_location('null_sync', ROOT / 'tools' / 'patch-wine-gl-null-sync.py')
    patch = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(patch)
    if changed != [patch.REL] or untracked:
        return False
    now = (Path(wine) / patch.REL).read_text()
    pinned = subprocess.run(['git', '-C', str(wine), 'show', 'HEAD:' + patch.REL], capture_output=True, text=True, check=True).stdout
    return now.count(patch.NEW) == 1 and now.replace(patch.NEW, patch.OLD, 1) == pinned


if __name__ == '__main__':
    ok = only_null_sync(Path(sys.argv[1]))
    print('mcd-opengl32-tree: ' + ('only BCD\'s round-707 patch (patch-wine-gl-null-sync.py)' if ok else 'other changes; left as it is'))
    sys.exit(0 if ok else 1)
