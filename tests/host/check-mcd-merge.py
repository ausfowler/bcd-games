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
"""
from pathlib import Path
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

if failures:
    raise SystemExit(f'{failures} check(s) failed')
print('check-mcd-merge: all passed')
