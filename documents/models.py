from django.db import models

# Kullanıcıların yüklediği makaleler için model
class Article(models.Model):
    title = models.CharField(max_length=255)  # Makale başlığı
    author_email = models.EmailField()  # Yazarın e-posta adresi
    pdf_file = models.FileField(upload_to='uploads/')  # PDF dosyası yükleme
    pdf_file_review = models.FileField(upload_to='uploads/',null=True)  # PDF dosyası yükleme
    created_at = models.DateTimeField(auto_now_add=True)  # Oluşturulma tarihi
    is_anonymized = models.BooleanField(default=False)  # Anonimleştirme durumu
    tracking_number = models.CharField(max_length=20, unique=True, blank=True)  # Takip numarası
    interest = models.CharField(max_length=255, blank=True, null=True)  # 📚 İlgi alanı

    def str(self):
        return self.title

class Review(models.Model):
    article = models.ForeignKey(Article, on_delete=models.SET_NULL, null=True, blank=True)
    reviewer_name = models.CharField(max_length=255)
    interest = models.CharField(max_length=255, blank=True, null=True)
    pdf_file_review = models.FileField(upload_to="uploads/", null=True, blank=True)  # anonimleştirilmiş versiyon
    pdf_file = models.FileField(upload_to="uploads/", null=True, blank=True)  # 🔹 orijinal dosya
    reviewer_comment = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Review for {self.article.title if self.article else 'No Article'} by {self.reviewer_name}"



# Editörün anonimleştirdiği bilgiler için model
class Anonymization(models.Model):
    article = models.OneToOneField(Article, on_delete=models.CASCADE)  # İlgili makale
    author_name_hidden = models.BooleanField(default=True)  # Yazar adı anonimleştirildi mi?
    author_email_hidden = models.BooleanField(default=True)  # E-posta anonimleştirildi mi?
    institution_hidden = models.BooleanField(default=True)  # Kurum bilgisi anonimleştirildi mi?

    def str(self):
        return f"Anonymization settings for {self.article.title}"

class Log(models.Model):
    tracking_number = models.CharField(max_length=20)
    status = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.tracking_number} - {self.status}"


class Mesaj(models.Model):
    icerik = models.TextField()
    zaman = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.icerik[:50]


class EncryptedWord(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    original_word = models.CharField(max_length=255)
    encrypted_word = models.TextField()

    def __str__(self):
        return f"{self.original_word} 🔒"
