# 📊 Planlanan İhaleler Takip Uygulaması

Bu uygulama, kamu veya özel sektördeki ihale süreçlerini uçtan uca yönetmek, planlanan işleri takip etmek ve veri tabanı üzerinden dinamik raporlama yapmak amacıyla geliştirilmiş **masaüstü tabanlı bir yönetim panelidir.**

## 🚀 Temel Özellikler

### 1. Dinamik İhale Yönetimi

- **Aktif ve Tamamlanan İhaleler:** İhaleleri durumlarına göre sekmeli bir yapıda (Aktif/Pasif) izleme imkanı.

- **Veri Giriş Formları:** İhale kayıt numarası, işin adı, yaklaşık maliyet ve ihale tarihi gibi kritik bilgilerin sisteme işlenmesi.

- **Gelişmiş Filtreleme:** Arama çubukları ve sütun bazlı filtreleme ile binlerce kayıt arasından saniyeler içinde arama yapabilme.

### 2. Akıllı Hesaplama ve Ceza Modülü

- **Gecikme Cezası Hesaplama:** Kısmi kabulün olmadığı durumlarda, ceza tutarını toplam sözleşme bedeli üzerinden otomatik hesaplayan yasal mevzuata uygun mantık.

- **Tarih Takibi:** Kritik teslim tarihlerini ve "Parti Son Teslim Tarihi" gibi özel alanları izleyerek kullanıcıyı bilgilendirme.

### 3. Veri Yönetimi ve Entegrasyon

- **SQLite Veritabanı:** Tüm verilerin yerel bir `veriler.db` dosyasında güvenli ve hızlı bir şekilde saklanması.

- **Dışa Aktarım (Export):** Mevcut ihale listelerinin analiz veya raporlama amacıyla **Excel** ve **CSV** formatlarına dönüştürülmesi.

- **Pandas Entegrasyonu:** Büyük veri setlerinin `concat`, `isna` ve veri tipi dönüşümleri (`convert_dtypes`) gibi fonksiyonlarla hızlı manipülasyonu.

### 4. Modern Kullanıcı Arayüzü (UI)

- **Framework:** Python tabanlı **PySide / PyQt** kütüphanesi ile geliştirilmiş kararlı arayüz.

- **Görsel Tasarım:** Kullanıcı dostu, modern ikonlar ve düzenli tablo görünümleri.

- **Dosya Bağımsızlığı:** Nuitka gibi araçlarla derlenerek, Python yüklü olmayan bilgisayarlarda da çalışabilen tekil `.exe` (veya Linux için çalıştırılabilir) format desteği.

## 🛠 Teknik Altyapı

| Bileşen            | Teknoloji                  |
| ------------------ | -------------------------- |
| **Dil**            | Python                     |
| **Arayüz**         | PySide / PyQt              |
| **Veritabanı**     | SQLite                     |
| **Veri Analizi**   | Pandas                     |
| **Stil / Tasarım** | Özel QSS (Qt Style Sheets) |
| **Derleme**        | Nuitka                     |

### 🛠 Geliştirme Metodolojisi

Bu uygulama, modern yazılım geliştirme teknikleri harmanlanarak hayata geçirilmiştir:

- **Geliştirici:** Mustafa Halil GÖRENTAŞ

- **Metodoloji:** **Vibe Coding** (Sezgisel ve yapay zeka destekli hızlı prototipleme) yaklaşımı ile inşa edilmiştir.

- **Teknoloji:** Python'un esnek yapısı ve `antigravity` felsefesiyle, karmaşık süreçler sade ve etkili çözümlere dönüştürülmüştür.

---

### ⚖️ Lisans ve Dağıtım

Bu proje **MIT Lisansı** altında korunmaktadır.

**Özetle:**

- **Özgürlük:** Bu yazılımı ticari veya kişisel projelerinizde kullanabilir, kopyalayabilir ve değiştirebilirsiniz.

- **Sorumluluk:** Yazılım "olduğu gibi" sunulur; kullanımından doğabilecek durumlarda geliştirici sorumluluk kabul etmez.

- **Atıf:** Yazılımın ve telif hakkı bildiriminin kopyaları, yazılımın tüm kopyalarına veya önemli bölümlerine dahil edilmelidir.

## 📅 Yakında Eklenecek Özellikler (Roadmap)

- **Web & Mobil Geçişi:** TypeScript ve Firebase altyapısı ile tarayıcı tabanlı erişim.

- **Görsel Dashboard:** İhale istatistiklerinin (toplam tutar, başarı oranı vb.) grafikler üzerinden gösterilmesi.

- **Bulut Senkronizasyonu:** Verilerin farklı cihazlar arasında anlık güncellenmesi.## Uygulama Özellikleri ve Ekran Görüntüleri;

## Uygulama Ekran Görüntüleric

![planlanan_ihaleler_01](img/planlanan_ihaleler_01.png)

![planlanan_ihaleler_02](img/planlanan_ihaleler_02.png)

![planlanan_ihaleler_03](img/planlanan_ihaleler_03.png)

![planlanan_ihaleler_04](img/planlanan_ihaleler_04.png)

![planlanan_ihaleler_05](img/planlanan_ihaleler_05.png)

![planlanan_ihaleler_06](img/planlanan_ihaleler_06.png)

![planlanan_ihaleler_07](img/planlanan_ihaleler_07.png)

![planlanan_ihaleler_08](img/planlanan_ihaleler_08.png)

![planlanan_ihaleler_09](img/planlanan_ihaleler_09.png)

![planlanan_ihaleler_08](img/planlanan_ihaleler_08.png)
