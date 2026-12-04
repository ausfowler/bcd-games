#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Mobile Claw Deck (MCD), a fork of BCD (https://github.com/thebcd69/bcd-games) by ausfowler.
# Includes work from BCD by thebcd69.
"""What a merge of a new BCD release can break in MCD without a conflict (added 2026-12-03, merge of BCD 0.1.724).

  1. MCD Cloud's catalog request (MCDCloudCardsLive.request(for:)) names every store BCDStoreFront has. A store BCD adds
     leaves the switch short and the IPA build fails an hour in (BCD 0.1.634's itch.io and EA did, 2026-11-07; 0.1.724
     added Amazon).
  2. The Claw Deck look as BCD's colour profile (MCDTheme.swift): every role BCDThemeProfile has, BCD's own readability
     rules (text 4.5:1 on every ground, button text 3:1 on the accents: validated() drops a profile that fails, silently),
     an id no bundled profile has, the four hooks in BCDTheme.swift, the Xcode project and BCD's theme check building it.
  3. With swiftc: the real store with no bundle (as here) starts on Claw Deck, lists it first, and goes back to it when the
     chosen profile is deleted; MCDTheme.profile passes validated().
  4. Two BCD 0.1.724 build steps a build from an empty cache stops at (MCD build #50): opengl32-optin.dll, refused because BCD's
     round-707 patch had changed dlls/opengl32 earlier in the build (tools/mcd-opengl32-tree.py, tried on a real git tree here),
     and dxcompiler-optin.dll, whose regenerated DxilConstants.h differed from DXC's with the runner's clang-format.
  5. BCD's weak-import check on MCD's code (MCD build #51): MCD Cloud compares dates by their seconds, its package asks for iOS 18,
     and the two safe imports it adds are listed with their reasons.
"""
from pathlib import Path
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / 'app' / 'Madeira'
failures = 0


def check(condition, label, detail=''):
    global failures
    print(('PASS: ' if condition else 'FAIL: ') + label + (f'\n      {detail}' if detail and not condition else ''))
    if not condition:
        failures += 1


# 1. MCD Cloud's store switch.
store_src = (APP / 'BCDStore.swift').read_text()
m = re.search(r'enum BCDStoreFront\b[^{]*\{\s*case ([a-z, ]+)\n', store_src)
stores = [s.strip() for s in m.group(1).split(',')] if m else []
check(len(stores) >= 6, "BCDStoreFront's cases are read from BCDStore.swift", str(stores))
cards = (APP / 'MCDCloudCardsLive.swift').read_text()
start = cards.index('static func request(for game: BCDGame)')
body = cards[start:cards.index('\n    }\n', start)]
named = set(re.findall(r'\.(\w+)', ' '.join(re.findall(r'^\s*case ([^:]+):', body, re.M))))
missing = [s for s in stores if s not in named]
check(not missing and 'default:' not in body, "MCD Cloud's request(for:) names every BCD store (and has no default to hide a new one)",
      f'missing: {missing}')

# 2. The Claw Deck profile.
theme = (APP / 'MCDTheme.swift').read_text()
colors = dict(re.findall(r'"(\w+)": "(#[0-9A-Fa-f]{6})"', theme))
core = (APP / 'BCDThemeCore.swift').read_text()
roles = re.findall(r'"(\w+)"', re.search(r'static let roles = \[([^\]]+)\]', core).group(1))
check(sorted(colors) == sorted(roles), "the Claw Deck profile sets every role BCDThemeProfile has", f'{sorted(colors)} vs {sorted(roles)}')


def luminance(hex_):
    c = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    hi, lo = sorted([luminance(a), luminance(b)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)


if sorted(colors) == sorted(roles):
    low = [f'{fg}/{bg} {contrast(colors[fg], colors[bg]):.2f}' for bg in ['ground', 'groundTop', 'surface', 'surfaceRaised', 'panel']
           for fg in ['text', 'textSoft', 'accentSoft'] if contrast(colors[fg], colors[bg]) < 4.5]
    low += [f'onAccent/{a} {contrast(colors["onAccent"], colors[a]):.2f}' for a in ['accent', 'accentSecondary']
            if contrast(colors['onAccent'], colors[a]) < 3]
    check(not low, "it passes BCD's readability rules (validated() would drop it and the app would start on BCD Violet)", ', '.join(low))
    check('rgb(foreground).contrast(with: rgb(background)) >= 4.5' in core and 'rgb("onAccent").contrast(with: rgb(accent)) >= 3' in core, "BCD's rules are still 4.5:1 for text and 3:1 for button text (as checked above)")
bundled = [p['id'] for p in json.loads((APP / 'BCDThemes.json').read_text())]
check('static let id = "mcd-claw-deck"' in theme and 'mcd-claw-deck' not in bundled and 'custom' != 'mcd-claw-deck',
      "its id is MCD's own, not a bundled profile's", str(bundled))
store = (APP / 'BCDTheme.swift').read_text()
hooks = ['self.presets = (presets ?? MCDTheme.withClawDeck(bundled ?? [.original])).compactMap { try? $0.validated() }   // MCD:',
         'current = self.presets[0]   // MCD:',
         'current = presets.first { $0.id == MCDTheme.id } ?? presets.first { $0.id == "bcd-violet" } ?? presets[0]   // MCD:',
         'store.current.id == BCDThemeProfile.original.id || store.current.id == MCDTheme.id ? nil']
check(all(store.count(h) == 1 for h in hooks) and store.count('MCDTheme') == 5,
      "BCDTheme.swift: Claw Deck first among the bundled profiles, where a new install starts and a deleted profile goes back to, no tint",
      str([h for h in hooks if store.count(h) != 1]))
pbx = (ROOT / 'app' / 'Madeira.xcodeproj' / 'project.pbxproj').read_text()
check('A1000F42 /* MCDTheme.swift in Sources */,' in pbx and 'path = MCDTheme.swift;' in pbx, 'the Xcode project builds MCDTheme.swift')
themes_check = (ROOT / 'tests' / 'host' / 'check-bcd-themes.py').read_text()
check('app/Madeira/MCDTheme.swift' in themes_check, "BCD's own theme check compiles MCDTheme.swift (BCDTheme.swift names it)")
style = (APP / 'BCDStyle.swift').read_text()
check('static var violet: Color { BCDThemeStore.shared.color("accent") }' in style and 'static var accent: Color { violet }' in style
      and 'design: .default) }' in style and 'static let padA' in style,
      "BCDStyle: BCD's profile colours, with MCD's accent, pad colours and Claw Deck type beside them")

# 3. The real store, compiled.
swiftc = shutil.which('swiftc')
if swiftc:
    driver = r'''
import Foundation
func require(_ ok: @autoclosure () -> Bool, _ label: String) { print((ok() ? "PASS: " : "FAIL: ") + label); if !ok() { exit(1) } }
let suite = "mcd-theme-" + UUID().uuidString
let defaults = UserDefaults(suiteName: suite)!
defer { defaults.removePersistentDomain(forName: suite) }
require((try? MCDTheme.profile.validated()) != nil, "MCDTheme.profile passes BCDThemeProfile.validated()")
let store = BCDThemeStore(defaults: defaults)
require(store.presets.first?.id == MCDTheme.id && store.current.id == MCDTheme.id, "a new install starts on Claw Deck, first in the list")
require(store.presets.filter { $0.id == MCDTheme.id }.count == 1, "Claw Deck is listed once")
store.select("bcd-violet")
require(BCDThemeStore(defaults: defaults).current.id == "bcd-violet", "a chosen BCD profile is kept")
try! store.saveAs("Mine")
store.deleteCurrent()
require(store.current.id == MCDTheme.id, "deleting the chosen profile goes back to Claw Deck")
'''
    with tempfile.TemporaryDirectory(prefix='mcd-theme-') as d:
        (Path(d) / 'main.swift').write_text(driver)
        built = subprocess.run([swiftc, str(APP / 'BCDThemeCore.swift'), str(APP / 'BCDTheme.swift'), str(APP / 'MCDTheme.swift'),
                                str(Path(d) / 'main.swift'), '-o', str(Path(d) / 'm')], capture_output=True, text=True)
        check(built.returncode == 0, 'the theme store compiles with MCDTheme.swift', built.stderr[-2000:])
        if built.returncode == 0:
            run = subprocess.run([str(Path(d) / 'm')], capture_output=True, text=True)
            print(run.stdout, end='')
            check(run.returncode == 0, 'the real store behaves', run.stderr[-1000:])
elif '--require-swift' in sys.argv:
    check(False, 'swiftc is required (--require-swift)')
else:
    print('SKIP: no swiftc here; the pre-flight runs this with --require-swift')

# 4. Two BCD 0.1.724 build steps that stopped MCD build #50 from an empty cache (2026-12-04).
extra = (ROOT / 'tools' / 'build-wine-extra-dlls.sh').read_text()
hook = extra.index('MCD_GL_NULL_SYNC=""')
ogl = extra.index('if [ -n "$OGL" ]; then\n    og=')
back = extra.index('if [ -n "$MCD_GL_NULL_SYNC" ]; then')
check(hook < ogl < back and 'python3 "$R/tools/mcd-opengl32-tree.py" "$R/wine"; then\n    git -C "$R/wine" checkout -- dlls/opengl32/unix_private.h && MCD_GL_NULL_SYNC=1' in extra
      and 'python3 "$R/tools/patch-wine-gl-null-sync.py" "$R/wine" || exit 1' in extra[back:back + 200]
      and 'git -C "$R/wine" diff --quiet -- dlls/opengl32 && grep -q "ios_wow_host_ptr"' in extra,
      "opengl32-optin.dll: BCD's own guard kept; before it the round-707 patch alone is undone for this DLL, after it applied again")
with tempfile.TemporaryDirectory(prefix='mcd-gl-') as d:
    w = Path(d)
    git = lambda *a: subprocess.run(['git', '-C', str(w), *a], capture_output=True, text=True, check=True)
    git('init', '-q'); git('config', 'user.email', 'x@x'); git('config', 'user.name', 'x')
    spec = importlib.util.spec_from_file_location('null_sync', ROOT / 'tools' / 'patch-wine-gl-null-sync.py')
    ns = importlib.util.module_from_spec(spec); spec.loader.exec_module(ns)
    (w / 'dlls' / 'opengl32').mkdir(parents=True)
    (w / ns.REL).write_text('#include "x.h"\nstruct ios_wow_host_ptr;\n' + ns.OLD + '/* end */\n')
    (w / 'dlls' / 'opengl32' / 'wgl.c').write_text('int x;\n')
    git('add', '-A'); git('commit', '-q', '-m', 'pin')
    tree = lambda: subprocess.run([sys.executable, str(ROOT / 'tools' / 'mcd-opengl32-tree.py'), str(w)], capture_output=True).returncode
    clean = tree()
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'patch-wine-gl-null-sync.py'), str(w)], capture_output=True, check=True)
    patched = tree()
    (w / 'dlls' / 'opengl32' / 'wgl.c').write_text('int y;\n')
    other_file = tree()
    git('checkout', '--', 'dlls/opengl32/wgl.c')
    (w / ns.REL).write_text((w / ns.REL).read_text() + '/* more */\n')
    more_in_header = tree()
    check(clean == 1 and patched == 0 and other_file == 1 and more_in_header == 1,
          'mcd-opengl32-tree.py: yes for the round-707 patch alone; no for a clean tree, another file or more in the header',
          f'clean {clean}, patched {patched}, other file {other_file}, more {more_in_header}')
dxc = (ROOT / 'tools' / 'build-dxcompiler.sh').read_text()
common = dxc[dxc.index('COMMON=('):dxc.index('cmake -S')]
check('-DHLSL_DISABLE_SOURCE_GENERATION=ON)' in common,
      "dxcompiler-optin.dll: DXC builds from its own generated sources (both configures), not regenerated with the runner's clang-format")

# 5. BCD's weak-import check (tools/check-weak-libsystem.py) on MCD's own code (MCD build #51, 2026-12-04).
qte = (ROOT / 'app' / 'MCDCloud' / 'Sources' / 'MCDCloud' / 'OpenNOW' / 'QueueTrendEstimator.swift').read_text()
check('time.timeIntervalSinceReferenceDate <= last.time.timeIntervalSinceReferenceDate' in qte and 'time <= last.time' not in qte,
      "MCD Cloud's queue estimate compares seconds, not Date's <= (new in iOS 27.2: its thunk calls NULL on a beta that lacks it)")
pkg = (ROOT / 'app' / 'MCDCloud' / 'Package.swift').read_text()
tools = re.match(r'// swift-tools-version:\s*(\d+)\.(\d+)', pkg)
check('platforms: [.iOS("18.0")],' in pkg and tools and (int(tools.group(1)), int(tools.group(2))) == (5, 9),
      "MCD Cloud's package asks for the app's own oldest iOS, 18, as a string (.v18 needs tools 6.0; the manifest is 5.9)")
swift = shutil.which('swift')
if swift:
    dumped = subprocess.run([swift, 'package', 'dump-package', '--package-path', str(ROOT / 'app' / 'MCDCloud')], capture_output=True, text=True)
    ios = [p for p in (json.loads(dumped.stdout).get('platforms', []) if dumped.returncode == 0 else []) if p.get('platformName') == 'ios']
    check(dumped.returncode == 0 and ios and ios[0].get('version') == '18.0',
          "swift reads MCD Cloud's manifest (what Xcode resolves first; build #52 stopped there) and finds iOS 18.0", dumped.stderr[-1500:])
elif '--require-swift' in sys.argv:
    check(False, 'swift is required (--require-swift) to read MCD Cloud\'s manifest')
else:
    print("SKIP: no swift here to read MCD Cloud's manifest; the pre-flight does")
weak = (ROOT / 'tools' / 'check-weak-libsystem.py').read_text()
check(weak.count('"MCD: ') == 2 and '"_aligned_alloc": "MCD: iOS 13; the app needs iOS 18' in weak,
      "check-weak-libsystem.py knows MCD's two, each with its reason (WebRTC's aligned_alloc, withTaskGroup's iOS 18 thunk)")

if failures:
    raise SystemExit(f'{failures} check(s) failed')
print('check-mcd-merge: all passed')
