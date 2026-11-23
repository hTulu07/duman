# Duman — tasarım

Tarih: 2026-11-23 · Durum: onay bekliyor

## Neden

Mac görünümünden sıkıldın. Ember "tek renk" olduğu için beğenilmedi. KDE Store'daki Nothing teması hoşuna gitti ama hazır bir tema istemiyorsun: "Nothing'i olduğu gibi kullanmak istesem kendim kurardım." Amaç, Nothing havasında ama kendimize ait bir masaüstü yapmak.

Seçimler:
- Nothing'den alınanlar: siyah + kırmızı sadelik, yan kartlar, Nothing telefon havası (noktalı yazı, Glyph ışıkları), grenli doku.
- Renk: kırmızı ve yanında 1-2 yardımcı renk.
- Yön: taslak **B "Şeffaf"**, onun da en koyu hali **B2 "Duman"** (`nothing-b-koyu.html`, ortadaki taslak).

## Hedefler

- Neredeyse siyah bir zemin. Duvar kağıdında Nothing Phone'un şeffaf arka kapağındaki gibi bobin, devre çizgileri, vidalar ve küçük teknik yazılar olacak, hepsi grenli.
- Açık gri ve siyah karışık, köşeleri yuvarlatılmış kare kartlar. Kontrast bu karışımdan gelecek.
- Renkler: kırmızı `#D71921` aktif ve önemli şeylerde, sarı `#FFC300` pil, uyarı ve oynat düğmesi gibi yerlerde. Geri kalanı gri tonlar.
- Büyük sayılarda noktalı (dot-matrix) yazı: saat, pil, sıcaklık.
- Kilit ekranından boot ekranına kadar her şey aynı görünümde olacak.

## İstenmeyenler

- Tek renk hissi (Ember'in hatası). Sarı ve açık kartlar bu yüzden şart.
- Abartı: her yeri kırmızıya boyamamak, Glyph ışıklarını göz yormayacak kadar az kullanmak.
- Nothing'in logosu ya da adı. Bu bizim temamız, adı Duman. "Pengu" adı da kullanılmayacak.
- Stok KDE widget'ları. Masaüstündeki kartları biz yazacağız.
- Kısayol değişikliği.

## Kısıtlar

- Fedora 44, KDE Plasma 6, Wayland. Kullanıcı düzeyinde sudo yok. Sistem parçaları (Plymouth, GRUB, giriş ekranı) `pkexec` ile kurulur.
- Ekrandaki yazılar İngilizce. Sistem arayüzü İngilizce olduğu için taslaktaki Türkçe etiketler İngilizce olacak.
- Tek komutla geri dönülebilmeli.

## Yaklaşımlar

1. **Ember'in altyapısı + yeni görünüm (seçildi).** Ember'de her şey tek bir renk dosyasından (`palette.py`) üretiliyordu ve çalıştığı denenmişti: renk şeması, pencere çerçevesi, Plasma teması, kontrol kartı, widget'lar, kilit ve açılış ekranı, boot/GRUB/giriş, kitty ve Zen. Ember'in sorunu kodu değil görünümüydü.
2. **Hazır Nothing temasını yamalamak.** Daha hızlı olurdu ama tema başkasına ait kalırdı ve kilit/boot ekranlarıyla uyuşmazdı. Senin "kendim kurardım" sözüne ters düşüyor.
3. **Sıfırdan yazmak.** Ember'de zaten çözülmüş sorunları baştan çözmek olurdu.

## Seçtiklerin

- Yön: B2 Duman.
- Yol: Ember'in altyapısı.
- Ad: **Duman**.

## Benim kararlarım (düzeltebilirsin)

**Proje**
- `~/Projects/duman`: Ember kopyalanır ve her yerde `ember` → `duman`, widget kimlikleri `org.duman.*` olur. Yeni bir git geçmişi başlatılır. Ember klasörüne dokunulmaz.

**Renkler**

| ad | renk |
|---|---|
| zemin | `#151515` |
| alt bar | `#0e0e0e` |
| pencere | `#1b1b1b` |
| yükseltilmiş yüzey | `#262626` |
| çizgi | `#2b2b2a` |
| yazı | `#eeeeec` |
| soluk yazı | `#7d7b76` |
| açık kart | `#e6e6e2` (üstündeki yazı `#111`) |
| siyah kart | `#000` |
| ana renk | kırmızı `#D71921` |
| yardımcı renk | sarı `#FFC300` |

Terminaldeki yeşil, mavi ve benzeri renkler bunlarla uyumlu olacak şekilde seçilecek.

**Yazı tipleri** (hepsi OFL lisanslı, Google Fonts'tan)
- **Doto:** noktalı, büyük sayılar için.
- **Space Grotesk:** arayüz.
- **Space Mono:** etiketler ve terminal.
- Kullanıcı fontlarına ve giriş ekranı için `/usr/local/share/fonts`'a kurulur.

**Düzen**
- **Alt bar:** tam genişlikte, 52 px. Soldan sağa:
  - kırmızı noktalı menü düğmesi
  - yuvarlak görev düğmeleri (aktif olan kırmızı)
  - tepsi
  - "● 2 notifications" hapı: tıklayınca kontrol merkezi açılır
  - noktalı saat
- **Masaüstü:**
  - Ortada solda büyük noktalı saat ve tarih (widget olarak, duvar kağıdına gömülü değil).
  - Sağ üstte 2 sütunlu kart ızgarası:
    - Battery: siyah kart, sarı dilimler
    - Weather: açık kart, şehir `~/.config/duman.conf` dosyasından, tıklayınca KWeather açılır
    - System: geniş açık kart. Satırda 20 noktalık CPU göstergesi, altında CPU/RAM/sıcaklık
    - Now Playing: geniş siyah kart, plak görünümü
  - Kartlar tıklanabilir, Mac'teki gibi ilgili uygulamayı açar.
- **Kontrol merkezi:** Ember'in kontrol kartındaki özelliklerin hepsi (Wi-Fi, Bluetooth, Rahatsız Etme, Gece ışığı, güç modu, ses ve parlaklık, ses çıkışı, bildirimler, kilitleme ve kapatma). Masaüstü kartı olmaktan çıkıp bardaki hapa bağlı bir açılır pencere olacak.

**Glyph ışıkları**
- Now Playing kartının üst kenarında ince kırmızı bir şerit olacak. Müzik çalarken yavaşça nabız gibi atacak.
- Yeni bildirim geldiğinde bardaki hapın noktası birkaç saniye yanıp sönecek.
- Başka yerde Glyph ışığı olmayacak.

**Pencereler**
- Yeni bir Aurorae "Duman" çerçevesi.
- Başlık solda, düğmeler sağda: küçült ve büyüt kısa yatay çizgi, kapat kırmızı nokta.
- Köşeler yuvarlak, 1 px'lik kenar çizgisi.
- GTK ve Brave'de Mac'ten kalan trafik ışıkları kaldırılacak.

**İkonlar**
- Papirus-Dark, klasörler gri.
- Mac'in Fedora-Mac ikon teması kullanılmayacak.

**Duvar kağıdı**
- PIL ile üretilir, ekran çözünürlüğünde: bobin, devre ızgarası, vidalar, "WIRELESS CHARGING · 15W" gibi küçük yazılar, gren.
- Kilit ve giriş ekranında aynı duvar kağıdının bulanık hali.

**Kilit, açılış, boot**
- Ember'deki yollar kullanılır, renk ve yazılar Duman'a çevrilir. Kilit ekranında büyük noktalı saat olacak.

**Uygulamalar**
- kitty renkleri, starship ve fastfetch (noktalı "FEDORA" başlığı) güncellenir.
- Zen'in `userChrome.css` dosyası Duman renklerine çevrilir.

**Geri dönüş**
- `restore.sh` seni Mac'e götürür, çünkü en son gerçekten kullandığın masaüstü o. Bunun için Nothing denemesinden önce alınan yedek ve Mac'in sistem kurulumları kullanılır.
- KDE Store'daki Nothing teması yüklü kalır, zararı yok.

**Mac'ten kalanlar**
- Kaldırılacaklar: Mac kilit ekranı betiği, Mac kitty teması, GTK trafik ışıkları.
- Kalacaklar: Ask Claude KRunner eklentisi, Dolphin yer imleri, oyun ayarları. Bunlar görünüm değil, işlev.

## Kurulumu yapana kalanlar

- Kartların tam piksel ölçüleri ve kart animasyonları.
- Hangi Plasma teması SVG'lerinin yeniden renklendirileceği.
- Terminal renk tablosunun ayrıntıları.

## Onaydan sonra

Adım adım bir uygulama planı çıkarılır. Sıra: renk dosyası → tema dosyaları → widget'lar → düzen → kilit ve açılış → sistem parçaları. Her adımdan sonra ekran görüntüsüyle kontrol edilir.
