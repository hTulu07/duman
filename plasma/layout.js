// Duman layout, step 1: the bar. Removes all panels and old desktop widgets.
// (Desktop widgets are added by widgets.js after a plasmashell restart, so they never overlap.)
// pinned apps (middle island)
var launchers = "applications:org.kde.dolphin.desktop,applications:kitty.desktop,applications:com.microsoft.VSCode.desktop,preferred://browser,applications:com.anthropic.Claude.desktop,applications:com.brave.Browser.flextop.brave-gdfaincndogidkdcdkhapmbffkckdkhn-Default.desktop,applications:md.obsidian.Obsidian.desktop,applications:io.github.htulu07.Penguchat.desktop,applications:org.telegram.desktop.desktop,applications:com.spotify.Client.desktop,applications:steam.desktop";

panels().forEach(function (p) { p.remove(); });

desktops().forEach(function (d) {
    d.widgets().forEach(function (w) {
        if (/^org\.(fedora|mac|gece|ember|duman)\./.test(w.type)) w.remove();
    });
});

// three floating islands on the bottom edge (mockup B): menu dot · apps · island/tray/pill/clock
function island(align) {
    var p = new Panel;
    p.location = "bottom";
    p.height = 52;
    p.lengthMode = "fit";
    p.alignment = align;
    p.floating = true;
    p.hiding = "none";
    p.screen = 0;
    return p;
}

var left = island("left");
var menu = left.addWidget("org.duman.menu");
menu.globalShortcut = "Alt+F1";       // Super opens the launcher with this shortcut (metadata also declares launchermenu)

var mid = island("center");
var tasks = mid.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", launchers.split(","));
tasks.writeConfig("maxStripes", 1);
tasks.writeConfig("groupingStrategy", 1);
tasks.writeConfig("showOnlyCurrentDesktop", false);
tasks.writeConfig("iconSpacing", 2);

var right = island("right");
right.addWidget("org.duman.island");
// app tray icons behind the arrow (ids from StatusNotifierItem.Id; apps with random ids, e.g. WARP, stay visible)
// + the hidden notifications applet, which shows the popups
var tray = right.addWidget("org.kde.plasma.systemtray");
tray.currentConfigGroup = ["General"];
tray.writeConfig("extraItems", ["org.kde.plasma.notifications"]);
tray.writeConfig("hiddenItems", ["org.kde.plasma.notifications","Xwayland Video Bridge","Pengulink","Discover Notifier_org.kde.DiscoverNotifier","Claude_status_icon_1","Penguchat","org.telegram.desktop","TelegramDesktop","steam","chrome_status_icon_1","spotify"]);
right.addWidget("org.duman.control");
right.addWidget("org.duman.clock");
print("panels " + left.id + " " + mid.id + " " + right.id);
