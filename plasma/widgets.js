// Duman layout, step 2: desktop widgets on the primary screen.
// Right column: control card, then calendar + weather. Left column: system, now playing, pomodoro.
var d = desktopForScreen(0);
var W = screenGeometry(0).width;
d.widgets().forEach(function (w) { if (/^org\.(fedora|mac|duman)\./.test(w.type)) w.remove(); });

var right = W - 24 - 332;
d.addWidget("org.duman.control", right, 24, 332, 470);
d.addWidget("org.duman.widget.calendar", right, 500, 164, 164);
d.addWidget("org.duman.widget.weather", right + 168, 500, 164, 164);

d.addWidget("org.duman.widget.system", 24, 24, 344, 150);
d.addWidget("org.duman.widget.nowplaying", 24, 184, 352, 150);
d.addWidget("org.duman.widget.pomodoro", 24, 344, 352, 150);
print("widgets on desktop " + d.id);
