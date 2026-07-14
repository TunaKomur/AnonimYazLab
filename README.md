# AnonimYazLab 📄🔒

Akademik makalelerin anonim hakem değerlendirme sürecini dijitalleştiren, Django tabanlı bir web uygulaması. Yüklenen PDF makalelerden yazar adı, e-posta ve kurum bilgisi gibi kimliksel veriler otomatik tespit edilip anonimleştirilir; makale konusuna uygun hakemler atanır ve değerlendirme süreci PDF üzerinde takip edilebilir hale getirilir.

Kocaeli Üniversitesi Bilgisayar Mühendisliği "Yazılım Laboratuvarı I" dersi kapsamında geliştirilmiştir.

## ✨ Özellikler

- PDF formatında makale yükleme, her makaleye otomatik takip numarası atama
- spaCy (transformer tabanlı NLP modeli) ile yazar adı, e-posta ve kurum bilgisi tespiti
- PyMuPDF (fitz) ile tespit edilen bilgilerin PDF üzerinde sansürlenmesi (redaction), orijinal dosyanın korunması
- Anahtar kelime eşleştirmeyle makale konusunun otomatik belirlenmesi (Yapay Zeka, Siber Güvenlik, Büyük Veri vb.)
- Editör panelinden konuya uygun hakem atama (mevcut hakem kaydı güncellenir, yeni kayıt oluşturulmaz)
- Hakem panelinde sadece kendine atanmış makaleleri görüntüleme ve değerlendirme yorumu ekleme
- Hakem yorumlarının hem veritabanına kaydedilmesi hem de PDF'in sonuna yeni sayfa olarak eklenmesi
- AES ile hassas verilerin şifrelenmesi

## 🛠️ Kullanılan Teknolojiler

- Python / Django 5.1
- PyMuPDF (fitz)
- spaCy + Transformers (en_core_web_trf)
- PyCryptodome (AES şifreleme)
- OpenCV, Pillow
- SQLite

## 🏗️ Mimari

- `Article` — yüklenen makale, anonimleştirme durumu, takip numarası, ilgi alanı
- `Review` — hakem ataması, hakem yorumu, yorumlu PDF
- `Log` — takip numarasına bağlı işlem geçmişi
- `EncryptedWord` — anonimleştirilen kelimelerin şifreli hali

## 🚀 Kurulum ve Çalıştırma

**Gereksinimler:** Python 3.12, pip

1. Depoyu klonlayın: `git clone <repo-url>`
2. Sanal ortam oluşturun ve etkinleştirin: `python3 -m venv venv && source venv/bin/activate`
3. Bağımlılıkları kurun: `pip install -r requirements.txt`
4. Ortam değişkenlerini tanımlayın (opsiyonel, tanımlanmazsa geliştirme değerleri kullanılır):
   `export DJANGO_SECRET_KEY="kendi-secret-keyiniz"`
   `export AES_SECRET_PASSPHRASE="kendi-passphraseniz"`
5. Veritabanı migrasyonlarını uygulayın: `python manage.py migrate`
6. Sunucuyu başlatın: `python manage.py runserver`

## 👥 Katkıda Bulunanlar

- **Tuna Kömür** — Kullanıcı arayüzü ve etkileşimleri, PDF işleme akışı, doğal dil işleme modellerinin entegrasyonu ve doğruluk testleri, hakem atama/filtreleme sisteminin tasarımı
- **Osman Aldemir** — Proje altyapısı, veritabanı ilişkileri, PyMuPDF/spaCy entegrasyonu, sansürleme mekanizması, editör paneli ve hakem atama mantığı

## 📚 Kaynaklar

- https://tr.wikipedia.org/wiki/AES
- https://www.youtube.com/watch?v=dIUTsFT2MeQ
- https://www.youtube.com/watch?v=SjbI0FAnsRU
- https://spacy.io/models
