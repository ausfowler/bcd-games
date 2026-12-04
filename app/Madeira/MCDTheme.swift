// SPDX-License-Identifier: GPL-3.0-only
// Mobile Claw Deck (MCD), a fork of BCD (https://github.com/thebcd69/bcd-games) by ausfowler.
// Includes work from BCD by thebcd69.
// Added 2026-12-03 (merge of BCD 0.1.724): the Claw Deck look as a colour profile of BCD's Appearance page.

/// MCD's look as one of BCD's colour profiles (BCDThemeCore.swift, BCDTheme.swift), first in the list and the one a new install
/// starts on, so BCDStyle's colours stay Claw Deck's while BCD's Appearance page (its presets, a main colour, import and export)
/// works as BCD made it. Values from Claw Deck 3.0 (src/look.rs, ausfowler/rusty-clawdeck), as BCDStyle held them before BCD
/// 0.1.724: INK 14,16,21; BLUE 26,159,255; MUTED/SOFT; glass 30,34,42; ready green 93,214,109; alert red 255,94,94.
/// onAccent is INK: white on Claw Deck blue is 2.8:1, under the 3:1 BCD requires of a profile (validated() would drop it).
enum MCDTheme {
    static let id = "mcd-claw-deck"
    static let profile = BCDThemeProfile(id: id, name: "Claw Deck", colors: [
        "ground": "#0A0B0F", "groundTop": "#16191F", "surface": "#1E222A", "surfaceRaised": "#262A33",
        "stroke": "#33373F", "text": "#F4F6F8", "textSoft": "#9DA4AC", "accent": "#1A9FFF",
        "accentSecondary": "#6BC6FF", "accentSoft": "#C3C8CF", "success": "#5DD66D", "warning": "#FFC24A",
        "danger": "#FF5E5E", "panel": "#111319", "onAccent": "#0E1015"
    ])

    /// BCD's bundled presets with Claw Deck first (once).
    static func withClawDeck(_ presets: [BCDThemeProfile]) -> [BCDThemeProfile] {
        [profile] + presets.filter { $0.id != id }
    }
}
