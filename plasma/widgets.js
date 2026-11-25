// Duman layout, step 2: desktop widgets on the primary screen (mockup B2).
// Big dot clock left of centre; 2-column card grid top-right. Plasma snaps widgets to a 16 px grid,
// so every position and size here is a multiple of 16 (cards draw 6 px inside → 12 px gaps).
// Old widgets are removed by layout.js BEFORE the plasmashell restart; removing here would make Plasma
// treat them as obstacles and shove the new cards around.
var d = desktopForScreen(0);
var W = screenGeometry(0).width;

var x0 = Math.floor((W - 16 - 352) / 16) * 16;
d.addWidget("org.duman.widget.bigclock", Math.floor(W * 0.40 / 16) * 16, 112, 560, 192);
d.addWidget("org.duman.widget.battery", x0, 16, 176, 176);
d.addWidget("org.duman.widget.weather", x0 + 176, 16, 176, 176);
d.addWidget("org.duman.widget.system", x0, 192, 352, 176);
d.addWidget("org.duman.widget.nowplaying", x0, 368, 352, 176);
d.addWidget("org.duman.widget.matrix", x0, 544, 352, 352);
print("widgets on desktop " + d.id);
