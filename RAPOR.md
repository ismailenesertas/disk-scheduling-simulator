# İşletim Sistemleri — Disk Zamanlama Algoritmaları Simülasyonu ve Performans Analizi

- **Öğrenci:** İsmail Enes Ertaş
- **Üniversite / Bölüm:** Karadeniz Teknik Üniversitesi, Of Teknoloji Fakültesi — Yazılım Mühendisliği
- **Ders:** İşletim Sistemleri
- **Konu:** Disk Zamanlama Algoritmaları (*Disk Scheduling Algorithms*)
- **Dönem:** 2026–2027 Güz Dönemi

---

## 1. Problem Tanımı

Bilgisayar sistemlerinde işlemci (CPU) ve ana bellek (RAM) erişimleri nanosaniye ölçeğinde gerçekleşirken, mekanik sabit disk sürücülerinde (HDD) veriye erişim milisaniye mertebesindedir. Bu hız uçurumu, disk giriş/çıkış (I/O) işlemlerini işletim sistemi performansındaki temel darboğazlardan biri hâline getirir.

Bir mekanik diskte veri erişim süresi (*Disk Access Time*) üç temel bileşenden oluşur:

1. **Arama Süresi (*Seek Time*):** Okuma/yazma kafasının hedef silindire (*track/cylinder*) mekanik olarak hareket etmesi için geçen süredir.
2. **Dönüş Gecikmesi (*Rotational Latency*):** Disk plakasının (*platter*) dönerek hedef sektörün kafa altına gelmesi için geçen süredir.
3. **Aktarım Süresi (*Transfer Time*):** Verinin disk ile ana bellek arasında aktarılması için geçen süredir.

Bu üç bileşen arasında en yüksek maliyete sahip ve işletim sistemi tarafından yazılımsal olarak doğrudan optimize edilebilen bileşen **arama süresidir**. Çoklu programlama ortamında birden fazla sürecin oluşturduğu disk I/O istekleri bir kuyrukta birikir. **Disk zamanlama problemi**, kuyruktaki bu silindir isteklerinin hangi sırada işleneceğini belirleyerek okuma/yazma kafasının toplam fiziksel hareket mesafesini en aza indirmeyi ve tüm istekler için adil bekleme süresi sağlamayı amaçlar.

---

## 2. Algoritmaların Açıklaması

Simülatörde literatürdeki 6 temel disk zamanlama algoritması gerçeklenmiştir:

| Algoritma | Çalışma Mantığı | Avantajları | Dezavantajları |
| :--- | :--- | :--- | :--- |
| **FCFS** (*First-Come, First-Served*) | İstekleri kuyruğa geliş sırasına göre işler. | Tamamen adildir, açlık (*starvation*) oluşmaz, uygulanması en basit yöntemdir. | Kafa disk boyunca düzensiz ileri-geri hareket eder; toplam kafa hareketi çok yüksektir. |
| **SSTF** (*Shortest Seek Time First*) | Her adımda mevcut kafa konumuna en yakın silindirdeki isteği seçer. | FCFS'ye kıyasla toplam kafa hareketini ciddi oranda düşürür. | Yakın bölgeye sürekli yeni istek gelirse uzak silindirlerde **açlık (*starvation*)** oluşur. |
| **SCAN** (*Asansör Algoritması*) | Kafa tek yönde disk ucuna kadar giderek yol üzerindeki istekleri işler, sınıra varınca yön değiştirir. | Açlık oluşmaz; yoğun disk yükü altında yüksek verimlilik sunar. | Son istekten sonra disk ucuna kadar gereksiz hareket yapar; bekleme süreleri konum bazlı dengesizdir. |
| **C-SCAN** (*Circular SCAN*) | SCAN gibi tek yönde hizmet verir; disk ucuna ulaşınca okuma yapmadan diğer uca (`0`) döner ve aynı yönde devam eder. | Tüm silindirler için daha **homojen (dengeli)** bekleme süresi sağlar. | Başa dönüş sıçraması toplam fiziksel hareket mesafesini artırır. |
| **LOOK** | SCAN algoritmasının optimize halidir; disk ucuna değil, mevcut yöndeki **son isteğe** kadar gidip yön değiştirir. | Gereksiz uç ziyaretlerini ortadan kaldırarak SCAN'den daha az kafa hareketi üretir. | Yön değişimi civarındaki istekler için küçük bekleme farkları oluşabilir. |
| **C-LOOK** | C-SCAN algoritmasının optimize halidir; yöndeki son isteğe kadar gider ve diğer taraftaki en uzak isteğe geçerek devam eder. | Hem homojen bekleme avantajını korur hem de gereksiz sınır ziyaretlerini eler. | Uygulaması FCFS ve SCAN'e göre görece daha karmaşıktır. |

---

## 3. Yazılım Mimarisi

Proje, **sorumlulukların ayrılması (*Separation of Concerns*)** prensibiyle iki katman hâlinde tasarlanmıştır:

- **`disk_scheduler.py` (Çekirdek Motor & CLI):** 6 algoritmanın saf Python gerçeklemelerini, `calculate_metrics()` fonksiyonunu ve komut satırı test menüsünü içerir.
- **`gui.py` (Masaüstü Arayüzü):** `CustomTkinter` ve `Matplotlib` kullanarak çekirdek motoru görselleştirir; hazır senaryo geçişi, canlı yön değişimi (`right`/`left`), rastgele kuyruk üretimi ve yüksek çözünürlüklü PNG dışa aktarımı sağlar.

---

## 4. Örnek Çalıştırma Çıktıları

### Senaryo 1: Klasik Ders Kitabı Referans Veri Seti (Silberschatz)

- **Disk Boyutu:** `0–199` (200 silindir)
- **Başlangıç Kafa Pozisyonu:** `53`
- **Başlangıç Yönü:** Sağa (Artan silindir yönü, `right`)
- **İstek Kuyruğu (8 istek):** `[98, 183, 37, 122, 14, 124, 65, 67]`

| Algoritma | Toplam Kafa Hareketi | Ortalama Arama Mesafesi | FCFS'ye Göre Değişim | Ziyaret Sırası |
| :--- | :---: | :---: | :---: | :--- |
| **FCFS** | 640 silindir | 80.00 | Referans | `53 → 98 → 183 → 37 → 122 → 14 → 124 → 65 → 67` |
| **SSTF** | **236 silindir** | **29.50** | **-%63.1** | `53 → 65 → 67 → 37 → 14 → 98 → 122 → 124 → 183` |
| **SCAN** | 331 silindir | 41.38 | -%48.3 | `53 → 65 → 67 → 98 → 122 → 124 → 183 → 199 → 37 → 14` |
| **C-SCAN** | 382 silindir | 47.75 | -%40.3 | `53 → 65 → 67 → 98 → 122 → 124 → 183 → 199 → 0 → 14 → 37` |
| **LOOK** | 299 silindir | 37.38 | -%53.3 | `53 → 65 → 67 → 98 → 122 → 124 → 183 → 37 → 14` |
| **C-LOOK** | 322 silindir | 40.25 | -%49.7 | `53 → 65 → 67 → 98 → 122 → 124 → 183 → 14 → 37` |

![Klasik Senaryo Kafa Hareket Yolları](outputs/klasik_ornek_seek_paths.png)

![Klasik Senaryo Toplam Hareket Karşılaştırması](outputs/klasik_ornek_comparison.png)

---

### Senaryo 2: Uç Kümeleme ve Açlık (*Starvation*) Testi

- **Disk Boyutu:** `0–199` | **Başlangıç Kafası:** `50` | **Yön:** Sağa (`right`)
- **İstek Kuyruğu (11 istek):** `[52, 48, 51, 49, 190, 53, 47, 50, 5, 54, 46]`

| Algoritma | Toplam Kafa Hareketi | Ortalama Arama Mesafesi | Uç İsteklerin (`5`, `190`) İşlenme Gözlemi |
| :--- | :---: | :---: | :--- |
| **FCFS** | 400 silindir | 36.36 | Geliş sırasına göre 5. ve 9. adımda işlenir; kafa iki kez uzun sıçrama yapar. |
| **SSTF** | **238 silindir** | **21.64** | `46–54` aralığındaki tüm yakın istekler bitmeden `5` ve `190` en sona (10. ve 11. sıraya) ötelenir. |
| **SCAN** | 343 silindir | 31.18 | Sağ tarama sırasında `190` erken işlenir, dönüşte `5` işlenir. |
| **C-SCAN** | 397 silindir | 36.09 | Tek yönlü dairesel tarama nedeniyle her iki uç da öngörülebilir sürede işlenir. |
| **LOOK** | 325 silindir | 29.55 | `190` silindirinden `199`'a gitmeden dönerek SCAN'den 18 silindir tasarruf sağlar. |
| **C-LOOK** | 369 silindir | 33.55 | `190`'dan doğrudan `5`'e geçerek C-SCAN'den 28 silindir tasarruf sağlar. |

![Uç Kümeleme Karşılaştırma Grafiği](outputs/uc_kumeleme_starvation_comparison.png)

---

## 5. Analiz ve Yorum

1. **Verimlilik Farkı:** Standart senaryoda FCFS `640` silindir ile en yüksek maliyeti üretirken, SSTF `236` silindir ile toplam kafa hareketini **%63,1 oranında azaltmıştır**. İsteklerin disk yüzeyine dağınık geldiği yüklerde sıralama tabanlı tüm algoritmalar FCFS'ye belirgin üstünlük kurmaktadır.
2. **SSTF ve Açlık (*Starvation*) İkilemi:** SSTF statik kuyruklarda en düşük toplam hareketi verse de Senaryo 2'de görüldüğü gibi `5` ve `190` numaralı uç istekleri kuyruğun en sonuna itmiştir. Dinamik gerçek sistemlerde `45–55` aralığına sürekli yeni istek gelmesi durumunda uç silindirlerdeki süreçler belirsiz süre boyunca yanıt alamaz.
3. **SCAN/C-SCAN yerine LOOK/C-LOOK Tercihi:** Standart senaryoda LOOK, `183`'ten sonra `199`'a gitmediği için SCAN'e göre **32 silindir (%9,7)**; C-LOOK ise `199` ve `0` uçlarını atlayarak C-SCAN'e göre **60 silindir (%15,7)** daha az hareket etmiştir. Bu nedenle pratik sistemlerde gereksiz sınır ziyaretleri yapmayan LOOK türevleri tercih edilir.
4. **C-SCAN Başa Dönüş Maliyeti:** Silberschatz standardı doğrultusunda C-SCAN'deki `199 → 0` geri dönüş mesafesi toplam fiziksel harekete dahil edilmiştir. Bu yüzden toplam mesafe (`382`) SCAN'den (`331`) yüksek görünse de C-SCAN'in temel amacı toplam mesafeyi değil, istekler arasındaki **bekleme süresi varyansını** en aza indirmektir.
5. **Modern Depolama Teknolojileri (SSD / NVMe):** Disk zamanlama algoritmaları mekanik kol ve dönen plakaya sahip HDD'ler için tasarlanmıştır. Katı hal sürücülerinde (SSD/NVMe) hareketli mekanik parça bulunmadığından *seek time* sabittir ve silindir sıralaması işlevini yitirir. Bu nedenle güncel Linux çekirdeklerinde SSD'ler için geleneksel asansör algoritmaları yerine **None (NOOP)**, **Kyber** veya çoklu kuyruk (*blk-mq*) tabanlı **BFQ** I/O zamanlayıcıları kullanılmaktadır.

---

## 6. Kaynakça

- Silberschatz, A., Galvin, P. B., & Gagne, G. *Operating System Concepts* (10th ed.). Wiley.
- Tanenbaum, A. S., & Bos, H. *Modern Operating Systems* (4th ed.). Pearson.