"""Cocoa Global Theme: one look-and-feel package per flavour and accent that sets
everything Cocoa makes in one go.

"Appearance settings" sets the colour scheme, Plasma Style, window decoration,
icons and cursors (application style stays Breeze, which takes the Cocoa colours;
the splash is Cocoa's own: the operating system's logo over a thin accent
progress line; wallpaper, fonts, lock screen and login are left alone). "Desktop and window layout" adds the Cocoa panel: one
44 px panel docked at the bottom with the launcher, an icons-only task manager,
the system tray and a clock (time over date); window buttons minimise, maximise,
close on the right, the app menu on the left.
"""
import json


def defaults(n):
    """n: dict of the component names (scheme, icons, plasma, cursors, decoration)."""
    return (
        "[kdeglobals][KDE]\nwidgetStyle=Breeze\n\n"
        f"[kdeglobals][General]\nColorScheme={n['scheme']}\n\n"
        f"[kdeglobals][Icons]\nTheme={n['icons']}\n\n"
        f"[plasmarc][Theme]\nname={n['plasma']}\n\n"
        f"[kcminputrc][Mouse]\ncursorTheme={n['cursors']}\n\n"
        "[kwinrc][org.kde.kdecoration2]\nlibrary=org.kde.kwin.aurorae\n"
        f"theme=__aurorae__svg__{n['decoration']}\nButtonsOnLeft=M\nButtonsOnRight=IAX\n\n"
        f"[ksplashrc][KSplash]\nTheme={n['splash']}\n"
    )


LAYOUT = """// Cocoa panel: one 44 px panel docked at the bottom (the A · Plate design).
var panel = new Panel;
panel.location = "bottom";
panel.height = 44;
panel.floating = false;

panel.addWidget("org.kde.plasma.kickoff");
panel.addWidget("org.kde.plasma.marginsseparator");

var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:org.kde.dolphin.desktop",
    "preferred://browser",
    "applications:org.kde.konsole.desktop",
    "applications:org.kde.discover.desktop",
    "applications:systemsettings.desktop"
]);

panel.addWidget("org.kde.plasma.marginsseparator");
panel.addWidget("org.kde.plasma.systemtray");

var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateDisplayFormat", "BelowTime");
"""


def _tint(hexv, t):
    """Mix a #rrggbb colour toward white by t (0..1) for the leading-tip glow."""
    r, g, b = (int(hexv[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(round(v + (255 - v) * t) for v in (r, g, b))


def splash_qml(bg, track, accent):
    """Splash A: the operating system's own logo, centred, with a thin accent line
    under it that fills smoothly in one clean 0% -> 100% cycle as Plasma starts.
    The logo is not ours: install.sh copies the file named by LOGO= in /etc/os-release
    into images/ (logo.svg or logo.png); if there is none, the Plasma logo is shown."""
    tip = _tint(accent, 0.38)
    return f"""// Cocoa splash (A): the OS logo over a thin accent progress line (one clean cycle).
import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {{
    id: root
    color: "{bg}"
    property int stage: 0
    readonly property bool animate: Kirigami.Units.longDuration > 1

    // ksplash counts up to 6 stages in bursts while the session starts. Every frame
    // catches up briskly when a stage arrives and otherwise drifts gently toward
    // 92 % so the bar never stalls or moves backwards, then finishes cleanly at 100 %
    // with one single sheen pass (no infinite loop).
    property real progress: 0
    property bool sheenDone: false

    FrameAnimation {{
        running: root.animate && root.progress < 1
        onTriggered: {{
            const dt = Math.min(frameTime, 0.05)
            const floor = root.stage >= 6 ? 1.0 : Math.min(1, Math.max(0, root.stage / 6))
            if (root.stage >= 6) {{
                root.progress += (1.0 - root.progress) * (1 - Math.exp(-10.0 * dt))
                if (root.progress > 0.996) {{
                    root.progress = 1.0
                }}
            }} else if (root.progress < floor) {{
                root.progress += (floor - root.progress) * (1 - Math.exp(-6.5 * dt))
            }} else {{
                root.progress += (0.92 - root.progress) * (1 - Math.exp(-0.28 * dt))
            }}
            if (!root.sheenDone && root.progress >= 0.98) {{
                root.sheenDone = true
                finishAnim.start()
            }}
        }}
    }}

    onStageChanged: {{
        if (!animate) {{
            progress = Math.min(1, Math.max(0, stage / 6))
        }}
    }}
    Component.onCompleted: {{
        if (!animate) {{
            progress = Math.min(1, Math.max(0, stage / 6))
        }}
    }}

    Item {{
        id: content
        anchors.fill: parent
        readonly property real size: Kirigami.Units.gridUnit * 8

        Item {{
            id: group
            anchors.centerIn: parent
            width: content.size * 1.45
            height: content.size * 1.34 + lineWrap.height

            Item {{
                id: logoWrap
                anchors.horizontalCenter: parent.horizontalCenter
                y: root.animate ? 8 : 0
                width: content.size
                height: content.size
                opacity: root.animate ? 0 : 1
                scale: root.animate ? 0.96 : 1

                Image {{
                    id: logo
                    anchors.fill: parent
                    sourceSize.width: content.size * 2
                    sourceSize.height: content.size * 2
                    fillMode: Image.PreserveAspectFit
                    asynchronous: true
                    smooth: true
                    source: "images/logo.svg"
                    onStatusChanged: if (status === Image.Error && source.toString().endsWith(".svg")) source = "images/logo.png"
                }}
                Kirigami.Icon {{
                    anchors.fill: parent
                    source: "start-here-kde-plasma"
                    visible: logo.status === Image.Error
                }}
            }}

            Item {{
                id: lineWrap
                anchors.bottom: parent.bottom
                width: parent.width
                height: Math.max(3, Math.round(Kirigami.Units.gridUnit / 5))
                opacity: root.animate ? 0 : 1

                Rectangle {{
                    id: line
                    anchors.fill: parent
                    radius: height / 2
                    color: "{track}"

                    Rectangle {{
                        id: fill
                        height: parent.height
                        radius: parent.radius
                        visible: root.progress > 0.002
                        opacity: Math.min(1, root.progress * 25)
                        width: Math.max(height, parent.width * root.progress)
                        clip: true
                        gradient: Gradient {{
                            orientation: Gradient.Horizontal
                            GradientStop {{ position: 0.0; color: "{accent}" }}
                            GradientStop {{ position: 0.65; color: "{accent}" }}
                            GradientStop {{ position: 1.0; color: "{tip}" }}
                        }}

                        // single completion sheen (runs once when the bar finishes)
                        Rectangle {{
                            id: sheen
                            width: line.width * 0.32
                            height: parent.height
                            radius: parent.radius
                            x: -width
                            visible: sheenAnim.running
                            gradient: Gradient {{
                                orientation: Gradient.Horizontal
                                GradientStop {{ position: 0.0; color: "transparent" }}
                                GradientStop {{ position: 0.5; color: Qt.rgba(1, 1, 1, 0.55) }}
                                GradientStop {{ position: 1.0; color: "transparent" }}
                            }}
                        }}
                    }}
                }}
            }}
        }}
    }}

    // Staggered entrance: logo settles in first, progress track follows shortly after
    ParallelAnimation {{
        running: root.animate
        NumberAnimation {{ target: logoWrap; property: "opacity"; to: 1; duration: 450; easing.type: Easing.OutCubic }}
        NumberAnimation {{ target: logoWrap; property: "scale"; to: 1; duration: 450; easing.type: Easing.OutCubic }}
        NumberAnimation {{ target: logoWrap; property: "y"; to: 0; duration: 450; easing.type: Easing.OutCubic }}
        SequentialAnimation {{
            PauseAnimation {{ duration: 140 }}
            NumberAnimation {{ target: lineWrap; property: "opacity"; to: 1; duration: 360; easing.type: Easing.OutCubic }}
        }}
    }}

    // Single completion cycle: one sheen sweep across the full bar, then a quiet fade-out
    SequentialAnimation {{
        id: finishAnim
        NumberAnimation {{
            id: sheenAnim
            target: sheen
            property: "x"
            from: -sheen.width
            to: line.width
            duration: 360
            easing.type: Easing.InOutQuad
        }}
        NumberAnimation {{
            target: line
            property: "opacity"
            to: 0
            duration: 240
            easing.type: Easing.OutCubic
        }}
    }}
}}
"""


def metadata(ident, name, desc):
    return json.dumps({
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {
            "Authors": [{"Name": "Cocoa"}],
            "Category": "",
            "Description": desc,
            "Id": ident,
            "License": "GPL-3.0",
            "Name": name,
            "Version": "1.0",
            "Website": "https://github.com/Zwe-Zwe/cocoa-icons",
        },
        "X-Plasma-APIVersion": "2",
    }, indent=4) + "\n"


def preview_svg(pal, accent, selection, light):
    """1920x1080 picture of a Cocoa desktop: a window, a popup and the panel."""
    P = pal
    acc = P[accent]
    dot = P["overlay2"] if light else P["overlay1"]
    sh = "0.16" if light else "0.45"
    o = []
    o.append(f'<rect width="1920" height="1080" fill="{P["crust"]}"/>')
    o.append(f'<defs><pattern id="d" width="36" height="36" patternUnits="userSpaceOnUse">'
             f'<circle cx="3" cy="3" r="1.4" fill="{P["surface0"]}"/></pattern>'
             f'<filter id="s" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="14" stdDeviation="18" '
             f'flood-color="#000" flood-opacity="{sh}"/></filter></defs>')
    o.append('<rect width="1920" height="1080" fill="url(#d)"/>')
    # a file-manager window: Mantle title bar and sidebar, Base content, one selected row
    wx, wy, ww, wh = 260, 150, 1060, 680
    o.append(f'<g filter="url(#s)"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="4" fill="{P["base"]}" '
             f'stroke="{P["surface0"]}" stroke-width="1.5"/></g>')
    o.append(f'<path d="M{wx + 4},{wy}H{wx + ww - 4}Q{wx + ww},{wy} {wx + ww},{wy + 4}V{wy + 54}H{wx}V{wy + 4}Q{wx},{wy} {wx + 4},{wy}Z" fill="{P["mantle"]}"/>')
    o.append(f'<rect x="{wx}" y="{wy + 54}" width="{ww}" height="1.5" fill="{P["surface0"]}"/>')
    o.append(f'<rect x="{wx + 64}" y="{wy + 21}" width="220" height="12" rx="6" fill="{P["surface1"]}"/>')
    o.append(f'<rect x="{wx + 22}" y="{wy + 16}" width="22" height="22" rx="4" fill="{P["blue"]}"/>')
    bx = wx + ww - 150
    o.append(f'<path d="M{bx},{wy + 28}H{bx + 18}" stroke="{P["subtext0"]}" stroke-width="2.4" stroke-linecap="round"/>')
    o.append(f'<rect x="{bx + 52}" y="{wy + 19}" width="17" height="17" rx="1" fill="none" stroke="{P["subtext0"]}" stroke-width="2.4"/>')
    o.append(f'<path d="M{bx + 104},{wy + 19}l16,16M{bx + 120},{wy + 19}l-16,16" stroke="{P["subtext0"]}" stroke-width="2.4" stroke-linecap="round"/>')
    o.append(f'<path d="M{wx},{wy + 55.5}H{wx + 270}V{wy + wh}H{wx + 4}Q{wx},{wy + wh} {wx},{wy + wh - 4}Z" fill="{P["mantle"]}"/>')
    o.append(f'<rect x="{wx + 270}" y="{wy + 55.5}" width="1.5" height="{wh - 56}" fill="{P["surface0"]}"/>')
    for i in range(7):
        y = wy + 90 + i * 52
        if i == 1:
            o.append(f'<rect x="{wx + 14}" y="{y - 14}" width="242" height="42" rx="3" fill="{selection}"/>')
        o.append(f'<rect x="{wx + 30}" y="{y}" width="16" height="14" rx="3" fill="{acc if i == 1 else P["overlay1"]}"/>')
        o.append(f'<rect x="{wx + 60}" y="{y + 2}" width="{120 + (i * 37) % 60}" height="10" rx="5" fill="{P["text"] if i == 1 else P["surface2"]}"/>')
    for r in range(3):
        for c in range(5):
            x, y = wx + 320 + c * 146, wy + 100 + r * 170
            sel = (r, c) == (0, 1)
            if sel:
                o.append(f'<rect x="{x - 14}" y="{y - 14}" width="128" height="150" rx="3" fill="{selection}"/>')
            o.append(f'<path d="M{x},{y + 8}Q{x},{y} {x + 8},{y}H{x + 34}L{x + 44},{y + 10}H{x + 92}Q{x + 100},{y + 10} {x + 100},{y + 18}V{y + 78}Q{x + 100},{y + 86} {x + 92},{y + 86}H{x + 8}Q{x},{y + 86} {x},{y + 78}Z" fill="{P["blue"] if (r + c) % 3 else acc}"/>')
            o.append(f'<rect x="{x + 10}" y="{y + 104}" width="80" height="10" rx="5" fill="{P["text"] if sel else P["surface2"]}"/>')
    # the volume popup above the tray
    px, py, pw, ph = 1500, 640, 380, 330
    o.append(f'<g filter="url(#s)"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="4" fill="{P["base"]}" stroke="{P["surface0"]}" stroke-width="1.5"/></g>')
    o.append(f'<path d="M{px + 4},{py}H{px + pw - 4}Q{px + pw},{py} {px + pw},{py + 4}V{py + 56}H{px}V{py + 4}Q{px},{py} {px + 4},{py}Z" fill="{P["mantle"]}"/>')
    o.append(f'<rect x="{px}" y="{py + 56}" width="{pw}" height="1.5" fill="{P["surface0"]}"/>')
    o.append(f'<rect x="{px + 20}" y="{py + 22}" width="150" height="12" rx="6" fill="{P["text"]}"/>')
    for i, (pct, col) in enumerate(((.64, acc), (.4, dot), (.82, acc))):
        y = py + 110 + i * 72
        if i == 0:
            o.append(f'<rect x="{px + 12}" y="{y - 34}" width="{pw - 24}" height="66" rx="3" fill="{P["mantle"]}"/>')
        o.append(f'<rect x="{px + 30}" y="{y - 20}" width="110" height="10" rx="5" fill="{P["surface2"]}"/>')
        tx, tw = px + 30, pw - 60
        o.append(f'<rect x="{tx}" y="{y + 6}" width="{tw}" height="6" rx="3" fill="{P["surface2"]}"/>')
        o.append(f'<rect x="{tx}" y="{y + 6}" width="{tw * pct}" height="6" rx="3" fill="{col}"/>')
        o.append(f'<circle cx="{tx + tw * pct}" cy="{y + 9}" r="12" fill="{col}"/>')
    # the panel
    o.append(f'<rect x="0" y="1014" width="1920" height="66" fill="{P["mantle"]}"/>')
    o.append(f'<rect x="0" y="1014" width="1920" height="1.5" fill="{P["surface0"]}"/>')
    # the launcher: a neutral app-grid glyph (the real one shows the system's own logo)
    o.append("".join(f'<rect x="{34 + c * 18}" y="{1029 + r * 18}" width="14" height="14" rx="3" fill="{acc}"/>'
                     for r in range(2) for c in range(2)))
    o.append(f'<rect x="80" y="1033" width="1.5" height="30" fill="{P["surface0"]}"/>')
    cols = [P["blue"], P["peach"], P["surface2"], P["green"], P["sapphire"], P["red"]]
    for i, col in enumerate(cols):
        x = 100 + i * 70
        if i == 0:
            o.append(f'<rect x="{x}" y="1020" width="62" height="54" rx="4" fill="{P["surface0"]}"/>')
            o.append(f'<rect x="{x + 19}" y="1068" width="24" height="3" rx="1.5" fill="{acc}"/>')
        elif i in (1, 2, 4):
            o.append(f'<rect x="{x + 27}" y="1068" width="9" height="3" rx="1.5" fill="{dot}"/>')
            if i == 1:
                o.append(f'<rect x="{x + 45}" y="1068" width="5" height="3" rx="1.5" fill="{acc}" fill-opacity="0.62"/>')
        o.append(f'<rect x="{x + 13}" y="1029" width="36" height="36" rx="9" fill="{col}"/>')
    for i in range(4):
        if i == 2:
            o.append(f'<rect x="{1618 + i * 44}" y="1020" width="44" height="54" rx="4" fill="{P["surface0"]}"/>')
            o.append(f'<rect x="{1629 + i * 44}" y="1068" width="22" height="3" rx="1.5" fill="{acc}"/>')
        o.append(f'<circle cx="{1640 + i * 44}" cy="1047" r="9" fill="none" stroke="{P["text"]}" stroke-width="2.6"/>')
    o.append(f'<rect x="1818" y="1034" width="70" height="12" rx="6" fill="{P["text"]}"/>')
    o.append(f'<rect x="1828" y="1052" width="60" height="9" rx="4.5" fill="{P["subtext1"]}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">{"".join(o)}</svg>'
