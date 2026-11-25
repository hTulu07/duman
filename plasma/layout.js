// Duman layout, step 1: the bar. Removes all panels and old desktop widgets.
// (Desktop widgets are added by widgets.js after a plasmashell restart, so they never overlap.)
// pinned apps of the old full-width bar (kept for reference; the drawer replaced them)
var launchers = "applications:org.kde.dolphin.desktop,applications:kitty.desktop,applications:com.microsoft.VSCode.desktop,preferred://browser,applications:com.anthropic.Claude.desktop,applications:com.brave.Browser.flextop.brave-gdfaincndogidkdcdkhapmbffkckdkhn-Default.desktop,applications:md.obsidian.Obsidian.desktop,applications:io.github.htulu07.Penguchat.desktop,applications:org.telegram.desktop.desktop,applications:com.spotify.Client.desktop,applications:steam.desktop";

panels().forEach(function (p) { p.remove(); });

desktops().forEach(function (d) {
    d.widgets().forEach(function (w) {
        if (/^org\.(fedora|mac|gece|ember|duman)\./.test(w.type)) w.remove();
    });
});

// one floating pill in the middle: drawer dot · open apps · island (timer/notification/song) · tray · pill · clock
var p = new Panel;
p.location = "bottom";
p.height = 52;
p.lengthMode = "fit";
p.alignment = "center";
p.floating = true;
p.hiding = "none";
p.screen = 0;

var menu = p.addWidget("org.duman.menu");
menu.globalShortcut = "Alt+F1";       // Super opens the launcher with this shortcut (metadata also declares launchermenu)
var tasks = p.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", []);              // no pinned apps: the drawer starts things, the bar shows what runs
tasks.writeConfig("maxStripes", 1);
tasks.writeConfig("groupingStrategy", 1);
tasks.writeConfig("showOnlyCurrentDesktop", false);
tasks.writeConfig("iconSpacing", 2);
p.addWidget("org.duman.island");
// app tray icons (Telegram, Steam…) behind the arrow + the hidden notifications applet, which shows the popups
var tray = p.addWidget("org.kde.plasma.systemtray");
tray.currentConfigGroup = ["General"];
tray.writeConfig("extraItems", ["org.kde.plasma.notifications"]);
// app tray icons go behind the arrow too (ids from StatusNotifierItem.Id; apps with random ids, e.g. WARP, stay visible)
tray.writeConfig("hiddenItems", ["org.kde.plasma.notifications","Xwayland Video Bridge","Pengulink","Discover Notifier_org.kde.DiscoverNotifier","Claude_status_icon_1","Penguchat","org.telegram.desktop","TelegramDesktop","steam","chrome_status_icon_1","spotify"]);
p.addWidget("org.duman.control");
p.addWidget("org.duman.clock");
print("panel " + p.id + " tray " + tray.id);
