// SPDX-License-Identifier: GPL-3.0-only
// Copyright 2026 thebcd69 (BCD)
// BCD Material: additional terms under GPL-3.0 section 7 apply; see LICENSE-BCD.md.
// Portions copyright 2026 Paulo Eduardo Correa (pauloec): the native iPhone Duo interface (Liquid Glass, system tabs, controller navigation, Windows desktop on Home), from thebcd69/bcd-games pull request #43; GPL-3.0-only, modified for BCD in November 2026. See THIRD-PARTY-NOTICES.md.
// Portions copyright 2026 creeper4004: colour profiles and Settings > Appearance, from thebcd69/bcd-games pull request #27; GPL-3.0-only, modified for BCD in November 2026. See THIRD-PARTY-NOTICES.md.

// Modified 2026-10-31 (ausfowler/bcd-games): the Claw Deck look -- ink ground, frosted
// glass, one blue accent, a white focus ring, Segoe-like (SF Pro) type.

import SwiftUI


/// Glass belongs to the control layer. Content cards retain an opaque reading surface.
private struct BCDGlassSurface<S: Shape>: ViewModifier {
    let shape: S
    var tint: Color?
    var interactive: Bool
    @Environment(\.accessibilityReduceTransparency) private var reduceTransparency
    @Environment(\.isEnabled) private var enabled

    @ViewBuilder func body(content: Content) -> some View {
        if reduceTransparency {
            content.background(BCDStyle.surfaceRaised, in: shape)
                .overlay(shape.stroke(BCDStyle.textSoft.opacity(0.5), lineWidth: 1))
        } else if #available(iOS 26.0, *) {
            content.glassEffect(.regular.tint(tint).interactive(interactive && enabled), in: shape)
        } else {
            content.background(.regularMaterial, in: shape)
                .overlay(shape.stroke(BCDStyle.stroke, lineWidth: 1))
        }
    }
}

extension View {
    func bcdGlass<S: Shape>(in shape: S, tint: Color? = nil, interactive: Bool = false) -> some View {
        modifier(BCDGlassSurface(shape: shape, tint: tint, interactive: interactive))
    }
}


/// Shared semantic palette. The historical color names remain as aliases so every BCD
/// screen follows the selected profile, including panels hosted in their own windows.
enum BCDStyle {
    static var ground: Color { BCDThemeStore.shared.color("ground") }
    static var groundTop: Color { BCDThemeStore.shared.color("groundTop") }
    static var surface: Color { BCDThemeStore.shared.color("surface") }
    static var surfaceRaised: Color { BCDThemeStore.shared.color("surfaceRaised") }
    static var stroke: Color { BCDThemeStore.shared.color("stroke") }
    static var text: Color { BCDThemeStore.shared.color("text") }
    static var textSoft: Color { BCDThemeStore.shared.color("textSoft") }
    static var violet: Color { BCDThemeStore.shared.color("accent") }
    static var fuchsia: Color { BCDThemeStore.shared.color("accentSecondary") }
    static var lavender: Color { BCDThemeStore.shared.color("accentSoft") }
    static var mint: Color { BCDThemeStore.shared.color("success") }
    static var alert: Color { BCDThemeStore.shared.color("danger") }
    static var amber: Color { BCDThemeStore.shared.color("warning") }
    static var panel: Color { BCDThemeStore.shared.color("panel") }
    static var onAccent: Color { BCDThemeStore.shared.color("onAccent") }

    static var backdrop: LinearGradient { LinearGradient(colors: [groundTop, ground, ground], startPoint: .top, endPoint: .bottom) }

    // MCD (Mobile Claw Deck): the Claw Deck look's own tokens and type, kept beside BCD's palette. The colours above follow BCD's
    // Appearance profile, whose default here is Claw Deck (MCDTheme.swift); these stay Claw Deck's whatever profile is chosen.
    /// Claw Deck's accent and its controller-glyph colours (look.rs `hint`).
    static var accent: Color { violet }
    static let ink = Color(red: 0.055, green: 0.063, blue: 0.082)           // #0E1015 INK
    static let padA = Color(red: 0.184, green: 0.659, blue: 0.310)          // #2FA84F
    static let padB = Color(red: 0.851, green: 0.220, blue: 0.227)          // #D9383A
    static let padX = Color(red: 0.153, green: 0.475, blue: 0.839)          // #2779D6
    static let padY = Color(red: 0.878, green: 0.663, blue: 0.110)          // #E0A91C
    /// Claw Deck's single-colour glow (BCD's runs violet to fuchsia).
    static var glow: LinearGradient { LinearGradient(colors: [violet.opacity(0.95), violet.opacity(0.55)], startPoint: .leading, endPoint: .trailing) }

    // Segoe UI on Claw Deck; SF Pro (the default design) is its counterpart on iOS. MCD: Claw Deck's weights, not BCD's rounded ones.
    static func title(_ size: CGFloat = 32) -> Font { .system(size: size, weight: .bold, design: .default) }
    static func heading(_ size: CGFloat = 19) -> Font { .system(size: size, weight: .semibold, design: .default) }
    static func body(_ size: CGFloat = 16) -> Font { .system(size: size, weight: .regular, design: .default) }
    static func label(_ size: CGFloat = 15) -> Font { .system(size: size, weight: .semibold, design: .default) }
    /// Claw Deck's spaced capitals ("GAMES", "SETTINGS"): use with .tracking(size * 0.16).
    static func caps(_ size: CGFloat = 15) -> Font { .system(size: size, weight: .bold, design: .default) }
}

/// The full-screen ground behind BCD's own screens, with the logo's glow at the top.
struct BCDBackdrop: View {
    var body: some View {
        // The light is an overlay, so it never sizes the backdrop: a fixed 420-point light
        // in the layout made screens shorter than that (a phone on its side) taller than the
        // screen, pushing their top and bottom bars off it.
        BCDStyle.backdrop
            .overlay(alignment: .top) {
                RadialGradient(colors: [Color.white.opacity(0.07), .clear], center: .top, startRadius: 0, endRadius: 420)
                    .frame(height: 420)
            }
            .clipped()
            .ignoresSafeArea()
    }
}

/// The BCD logo (the app icon's artwork, 256 px: enough for 84 pt at 3x) with the platform's corner and a soft glow.
struct BCDLogoMark: View {
    var size: CGFloat = 76
    var body: some View {
        Image("BCDLogo")
            .resizable()
            .interpolation(.high)
            .frame(width: size, height: size)
            .clipShape(RoundedRectangle(cornerRadius: size * 0.2237, style: .continuous))
            .shadow(color: Color.black.opacity(0.5), radius: size * 0.2, y: size * 0.06)
            .accessibilityLabel("BCD")
    }
}

/// The main action: Claw Deck's focused button -- blue glass fill, white 2 pt ring, soft blue glow.
/// BCD's native Duo interface (BCDDuoFeatures, opt-in) keeps BCD's Liquid Glass capsule.
struct BCDPrimaryButtonStyle: ButtonStyle {
    @Environment(\.isEnabled) private var enabled
    @ViewBuilder func makeBody(configuration: Configuration) -> some View {
        if BCDDuoFeatures.active {
        configuration.label
            .font(BCDStyle.label(17))
            .foregroundStyle(.white)
            .frame(maxWidth: .infinity, minHeight: 54)
            .bcdGlass(in: Capsule(), tint: BCDStyle.violet, interactive: true)
            .opacity(enabled ? 1 : 0.45)
        } else {
        let shape = RoundedRectangle(cornerRadius: 14, style: .continuous)
        configuration.label
            .font(BCDStyle.label(17))
            .foregroundStyle(.white)
            .frame(maxWidth: .infinity, minHeight: 54)
            .background(LinearGradient(colors: [BCDStyle.accent.opacity(0.62), BCDStyle.accent.opacity(0.28)],
                                       startPoint: .leading, endPoint: .trailing), in: shape)
            .overlay(shape.strokeBorder(Color.white, lineWidth: 2))
            .shadow(color: BCDStyle.accent.opacity(configuration.isPressed ? 0.15 : 0.35), radius: 12)
            .opacity(enabled ? 1 : 0.45)
            .scaleEffect(configuration.isPressed ? 0.98 : 1)
            .animation(.easeOut(duration: 0.12), value: configuration.isPressed)
        }
    }
}

/// A quiet second choice: lavender text, full width so it is easy to reach.
struct BCDSecondaryButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(BCDStyle.label(16))
            .foregroundStyle(BCDStyle.lavender.opacity(configuration.isPressed ? 0.6 : 1))
            .frame(maxWidth: .infinity, minHeight: 46)
            .contentShape(Rectangle())
    }
}

/// An outlined alternative to the primary action.
struct BCDOutlineButtonStyle: ButtonStyle {
    @ViewBuilder func makeBody(configuration: Configuration) -> some View {
        if BCDDuoFeatures.active {
        configuration.label
            .font(BCDStyle.label(16))
            .foregroundStyle(BCDStyle.text)
            .frame(maxWidth: .infinity, minHeight: 50)
            .bcdGlass(in: Capsule(), interactive: true)
        } else {
        configuration.label
            .font(BCDStyle.label(16))
            .foregroundStyle(BCDStyle.text)
            .frame(maxWidth: .infinity, minHeight: 50)
            .background(BCDStyle.surface.opacity(configuration.isPressed ? 0.6 : 0.85),
                        in: RoundedRectangle(cornerRadius: 14, style: .continuous))
            .overlay(RoundedRectangle(cornerRadius: 14, style: .continuous).strokeBorder(Color.white.opacity(0.14), lineWidth: 1))
        }
    }
}

extension View {
    /// A card in Claw Deck's frosted glass (look.rs `glass`): blurred backdrop, a light top sheen,
    /// a white hairline and a soft shadow, radius 16.
    func bcdCard(padding: CGFloat = 16) -> some View {
        self.padding(padding)
            .frame(maxWidth: .infinity, alignment: .leading)
            .bcdGlass(cornerRadius: 16)
    }

    /// Claw Deck's glass panel for any view.
    func bcdGlass(cornerRadius: CGFloat = 16) -> some View {
        let shape = RoundedRectangle(cornerRadius: cornerRadius, style: .continuous)
        return self
            .background {
                ZStack {
                    shape.fill(.ultraThinMaterial).environment(\.colorScheme, .dark)
                    shape.fill(BCDStyle.surface.opacity(0.55))
                    shape.fill(LinearGradient(colors: [Color.white.opacity(0.12), Color.white.opacity(0.04)],
                                              startPoint: .top, endPoint: .bottom))
                }
                .shadow(color: .black.opacity(0.37), radius: 15, y: 9)
            }
            .overlay(shape.strokeBorder(Color.white.opacity(0.13), lineWidth: 1))
    }

    /// Claw Deck's focus treatment (look.rs `focus_fill`): blue wash, white 2 pt ring, blue glow.
    func bcdFocusRing(_ on: Bool, cornerRadius: CGFloat = 14) -> some View {
        let shape = RoundedRectangle(cornerRadius: cornerRadius, style: .continuous)
        return self
            .background {
                if on {
                    shape.fill(LinearGradient(colors: [BCDStyle.accent.opacity(0.32), BCDStyle.accent.opacity(0.10)],
                                              startPoint: .leading, endPoint: .trailing))
                        .shadow(color: BCDStyle.accent.opacity(0.35), radius: 11)
                }
            }
            .overlay { if on { shape.strokeBorder(Color.white, lineWidth: 2) } }
    }
}
