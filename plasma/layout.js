// Duman layout, step 1: the bar. Removes all panels and old desktop widgets.
// (Desktop widgets are added by widgets.js after a plasmashell restart, so they never overlap.)
var launchers = "applications:org.kde.dolphin.desktop,applications:kitty.desktop,applications:com.microsoft.VSCode.desktop,preferred://browser,applications:com.brave.Browser.flextop.brave-fmpnliohjhemenmnlpbfagaolkdacoja-Default.desktop,applications:com.brave.Browser.flextop.brave-gdfaincndogidkdcdkhapmbffkckdkhn-Default.desktop,applications:md.obsidian.Obsidian.desktop,applications:io.github.htulu07.Penguchat.desktop,applications:org.telegram.desktop.desktop,applications:com.spotify.Client.desktop,applications:steam.desktop";

panels().forEach(function (p) { p.remove(); });

desktops().forEach(function (d) {
    d.widgets().forEach(function (w) {
        if (/^org\.(fedora|mac|gece|ember|duman)\./.test(w.type)) w.remove();
    });
});

var p = new Panel;
p.location = "bottom";
p.height = 52;
p.lengthMode = "fill";
p.floating = false;
p.hiding = "none";
p.screen = 0;

p.addWidget("org.duman.menu");
var tasks = p.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", launchers.split(","));
tasks.writeConfig("maxStripes", 1);
tasks.writeConfig("groupingStrategy", 1);
tasks.writeConfig("showOnlyCurrentDesktop", false);
tasks.writeConfig("iconSpacing", 2);
p.addWidget("org.kde.plasma.panelspacer");
// app tray icons (Telegram, Steam…) + the notifications applet, which shows the popups
var tray = p.addWidget("org.kde.plasma.systemtray");
tray.currentConfigGroup = ["General"];
tray.writeConfig("extraItems", ["org.kde.plasma.notifications"]);
tray.writeConfig("hiddenItems", ["org.kde.plasma.notifications"]);
p.addWidget("org.duman.control");
p.addWidget("org.duman.clock");
print("panel " + p.id + " tray " + tray.id);
