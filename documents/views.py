from django.shortcuts import render, redirect
from django.core.files.storage import default_storage
from .models import Article
import random
import string
import os
from django.conf import settings
from django.shortcuts import render, get_object_or_404
from django.http import FileResponse, HttpResponse
import os
import re
##################################################################################################################################################
from django.shortcuts import render, get_object_or_404
from .models import Article
import fitz  # PyMuPDF
import spacy
from transformers import pipeline
from django.http import JsonResponse
from .export_key import alan_atama_metinden

from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404, redirect
from .models import Article, Review, Log, Mesaj
import spacy
import cv2
import numpy as np
from PIL import Image
import io
from datetime import datetime
from Crypto.Cipher import AES
import base64
import hashlib
from django.conf import settings





AES_SECRET_KEY = hashlib.sha256(os.environ.get("AES_SECRET_PASSPHRASE", "yazlab2-super-sifre").encode()).digest()  # Gizli anahtar (32 byte)
AES_IV = b"ThisIsFixedIV456"  # 16 byte sabit IV

def pad(s):
    return s + (16 - len(s) % 16) * chr(16 - len(s) % 16)

def unpad(s):
    return s[:-ord(s[-1])]

def encrypt_word(word):
    cipher = AES.new(AES_SECRET_KEY, AES.MODE_CBC, AES_IV)
    padded = pad(word)
    encrypted = cipher.encrypt(padded.encode())
    return base64.b64encode(encrypted).decode()

def decrypt_word(encrypted_b64):
    cipher = AES.new(AES_SECRET_KEY, AES.MODE_CBC, AES_IV)
    decoded = base64.b64decode(encrypted_b64)
    decrypted = cipher.decrypt(decoded).decode()
    return unpad(decrypted)









nlp_spacy = spacy.load("en_core_web_trf")  # Spacy'nin EN GÜÇLÜ modeli (transformers tabanlı)

def extract_authors_with_spacy(pdf_text):
    """Spacy ile kesin isim-soyisim tespiti"""
    # Önce abstract öncesini al
    match = re.search(r"(.*?)\bAbstract\b", pdf_text, re.DOTALL | re.IGNORECASE)
    text_to_process = match.group(1) if match else pdf_text[:1500]  # İlk 1500 karakter
    
    # Metni işle
    doc = nlp_spacy(text_to_process)
    
    # İsim soyisim patternleri
    authors = []
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            # İsim soyisim kontrolü (en az 2 kelime)
            parts = ent.text.split()
            if len(parts) >= 2 and all(len(part) > 2 for part in parts):
                authors.append(ent.text.strip())
    
    # Temizleme
    authors = list(set(authors))  # Tekrarları kaldır
    authors = [a for a in authors if not any(c.isdigit() for c in a)]  # Sayı içerenleri at
    
    return ", ".join(authors) if authors else "Bilinmiyor"



def extract_text_from_pdf(pdf_path):
    """PDF dosyasından metin çıkaran fonksiyon"""
    text = ""
    with fitz.open(pdf_path) as doc:
        for page in doc:
            text += page.get_text("text") + "\n"
    return text

import spacy
from spacy.matcher import PhraseMatcher

# Spacy'nin transformer tabanlı en güçlü modeli


# Özel kurum patternleri 
ORG_PATTERNS = [
    "University", "Institute", "College", "Department",
    "Ministry", "Laboratory", "Center", "Faculty"
]

def extract_institutions_with_spacy(pdf_text):
    """Gelişmiş kurum tespiti için Spacy TRF modeli"""
    
    match = re.search(r"(.*?)\bAbstract\b", pdf_text, re.DOTALL | re.IGNORECASE)
    text_to_process = match.group(1) if match else pdf_text[:2000]  # İlk 2000 karakter
    
    doc = nlp_spacy(text_to_process)
    
    # 1. Spacy'nin ORG entity'leri
    institutions = set()
    for ent in doc.ents:
        if ent.label_ == "ORG" and len(ent.text) >= 4:
            clean_ent = ' '.join(ent.text.split())  # Fazla boşlukları temizle
            institutions.add(clean_ent)
    
    # 2. Özel pattern eşleştirme 
    matcher = PhraseMatcher(nlp_spacy.vocab)
    patterns = [nlp_spacy(text) for text in ORG_PATTERNS]
    matcher.add("ORG_PATTERNS", patterns)
    
    for match_id, start, end in matcher(doc):
        span = doc[start:end]
        institutions.add(span.text)
    
    # 3. Filtreleme (gereksiz kelimeleri çıkar)
    EXCLUDE_WORDS = {"IEEE", "EEG", "Conference", "Proceedings", "Volume"}
    filtered = [
        inst for inst in institutions 
        if not any(exclude in inst for exclude in EXCLUDE_WORDS)
        and len(inst.split()) >= 2  # Tek kelimelik kurumları filtrele
    ]
    
    return ", ".join(sorted(filtered)) if filtered else "Bulunamadı"



def makale_incele(request, makale_id):
    """Makale inceleme sayfasını açan fonksiyon"""
    makale = get_object_or_404(Article, id=makale_id)
    pdf_text = extract_text_from_pdf(makale.pdf_file.path)  # PDF'ten metni al

    # Eğer interest daha önce atanmadıysa şimdi ata ve kaydet
    if not makale.interest:
        ilgi_alani = alan_atama_metinden(pdf_text)
        makale.interest = ilgi_alani
        makale.save()

    # Diğer analizleri yap
    kurum_bilgisi = extract_institutions_with_spacy(pdf_text)
    email_bilgisi = extract_emails(pdf_text)
    extracted_names = extract_authors_with_spacy(pdf_text)

    return render(request, "incele.html", {
        "article": makale,
        "kurum_bilgisi": kurum_bilgisi,
        "email_bilgisi": email_bilgisi,
        "author_names": extracted_names,
        "ilgi_alani": makale.interest
    })

####################################################################################################################################################

def makale_indir(request, makale_id):
    """PDF dosyasını indiren fonksiyon."""
    makale = get_object_or_404(Article, id=makale_id)

    # Dosyanın tam yolunu al
    file_path = os.path.join(settings.MEDIA_ROOT, str(makale.pdf_file))

    if os.path.exists(file_path):
        return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=os.path.basename(file_path))
    else:
        return HttpResponse("Dosya bulunamadı!", status=404)
def anasayfa(request):
    return render(request, 'anasayfa.html')  

def editor_sayfasi(request):
        # Tüm makaleleri göster (Yüklenen Makaleler tablosu)
    articles = Article.objects.all().order_by('-created_at')

    # Sadece anonimleştirilmiş olanları göster (Anonimleştirilmiş Makaleler tablosu)
    anonymized_articles = Article.objects.filter(is_anonymized=True, pdf_file_review__isnull=False).order_by('-created_at')

    reviewers = Review.objects.all()
    logs = Log.objects.all().order_by('-timestamp')
    mesajlar = Mesaj.objects.all().order_by('-zaman')

    # Editör mesaj gönderiyorsa
    if request.method == "POST" and "mesaj_gonder" in request.POST:
        mesaj_icerik = request.POST.get("mesaj")
        if mesaj_icerik:
            Mesaj.objects.create(icerik=f"editör - {mesaj_icerik}")
        Log.objects.create(
        tracking_number="Sistem",
        status="Editör mesaj gönderdi",
        timestamp=datetime.now()
    )



    return render(request, "editor.html", {
        "articles": articles,
        "anonymized_articles": anonymized_articles,
        "reviewers": reviewers,
        "logs": logs,
        "mesajlar": mesajlar
    })



def hakem_sayfasi(request):
    return render(request, "hakem.html")

@csrf_exempt
def hakem_atama(request, makale_id):
    if request.method == "POST":
        reviewer_name = request.POST.get("reviewer_name")
        confirm = request.POST.get("confirm") == "true"

        if reviewer_name:
            article = get_object_or_404(Article, id=makale_id)

            # Bu makale zaten bir hakeme atanmış mı?
            onceki_review = Review.objects.filter(article=article).first()

            # Eğer atanmışsa ama onay verilmemişse => onay ekranı çıkar
            if onceki_review and not confirm:
                return redirect("editor_sayfasi")  

            # Eğer onay verilmişse => önceki hakemden kaldır
            if onceki_review:
                onceki_review.article = None
                onceki_review.save()

            # Yeni hakem zaten var mı? (reviewer_name ile)
            mevcut_hakem = Review.objects.filter(reviewer_name=reviewer_name, article__isnull=True).first()
            if mevcut_hakem:
                mevcut_hakem.article = article
                mevcut_hakem.pdf_file = article.pdf_file  
                mevcut_hakem.save()
            else:
                # Eğer boşta hakem yoksa yeni oluştur
                Review.objects.create(
                    reviewer_name=reviewer_name,
                    interest=article.interest,
                    article=article,
                    pdf_file=article.pdf_file  
                )

            # Log kaydı
            Log.objects.create(
                tracking_number=article.tracking_number,
                status="Hakeme atandı",
                timestamp=datetime.now()
            )

            request.session["atama_basarili"] = makale_id

    return redirect("editor_sayfasi")





    
def hakem_sayfasi(request):
    reviewer_name = request.GET.get('reviewer')
    reviewers = Review.objects.values_list('reviewer_name', flat=True).distinct()

    reviews = []
    if reviewer_name:
        # Seçilen hakeme atanmış review
        reviews = Review.objects.filter(reviewer_name=reviewer_name, article__isnull=False)

    return render(request, 'hakem.html', {
        'reviewers': reviewers,
        'selected_reviewer': reviewer_name,
        'reviews': reviews
    })



@csrf_exempt
def yorum_ekle(request, review_id):
    from .models import EncryptedWord

    review = get_object_or_404(Review, id=review_id)

    if request.method == "POST":
        yorum = request.POST.get("yorum")

        if yorum and review.pdf_file:
            original_path = review.pdf_file.path
            doc = fitz.open(original_path)

            # Şifreli kelimeleri veritabanından al
            sifreli_kelimeler = EncryptedWord.objects.filter(article=review.article)

            # Her sayfadaki * ile maskelenmiş yerleri çözüp eski haline getir
            for page in doc:
                text = page.get_text("text")
                for sifreli in sifreli_kelimeler:
                    try:
                        original = sifreli.original_word
                        yildizli = "*" * len(original)
                        if yildizli in text:
                            text_instances = page.search_for(yildizli)
                            for inst in text_instances:
                                rect = fitz.Rect(inst)
                                page.insert_text(rect.tl, original, fontsize=12, color=(0, 0, 0))
                    except Exception as e:
                        print(f"Çözümleme hatası: {e}")

            # Yorum ekle
            yorum_baslik = f"Hakem: {review.reviewer_name}\n"
            yeni_yorum = yorum_baslik + yorum + "\n\n"

            # Son sayfayı kontrol et
            son_sayfa = doc[-1]
            mevcut_yorum = son_sayfa.get_text("text")

            if "Hakem:" in mevcut_yorum:
                doc.delete_page(-1)
                yeni_icerik = mevcut_yorum + yeni_yorum
            else:
                yeni_icerik = yeni_yorum

            # Yeni yorum sayfasını ekle
            doc.insert_page(
                -1,
                text=yeni_icerik,
                fontsize=12,
                width=595,
                height=842
            )

            #6. Kaydet ve güncelle
            base = os.path.splitext(os.path.basename(original_path))[0]
            new_name = f"{base}_commented.pdf"
            new_path = os.path.join(settings.MEDIA_ROOT, "uploads", new_name)
            doc.save(new_path)

            with open(new_path, "rb") as f:
                review.pdf_file.save(new_name, ContentFile(f.read()), save=False)

            with open(new_path, "rb") as f:
                review.article.pdf_file.save(new_name, ContentFile(f.read()), save=True)

            review.reviewer_comment = yorum
            review.save()

            Log.objects.create(
                tracking_number=review.article.tracking_number,
                status="Hakem yorum ekledi",
                timestamp=datetime.now()
            )

    return redirect("hakem_sayfasi")








def blur_faces_in_pdf(pdf_bytes):
    """PDF'teki tüm sayfalarda insan yüzlerini bulanıklaştırıp yeni PDF döner"""
    import io
    doc = fitz.open("pdf", pdf_bytes)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    new_doc = fitz.open()

    for page in doc:
        # Sayfayı resme çevir
        pix = page.get_pixmap(dpi=150)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

        # Yüzleri bul ve blur uygula
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)

        for (x, y, w, h) in faces:
            face = img_cv[y:y+h, x:x+w]
            face = cv2.GaussianBlur(face, (99, 99), 30)
            img_cv[y:y+h, x:x+w] = face

        # İşlenmiş sayfayı tekrar PDF'e çevir
        final_img = Image.fromarray(cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)).convert("RGB")
        img_buffer = io.BytesIO()
        final_img.save(img_buffer, format="PNG")
        img_data = img_buffer.getvalue()

        # Yeni bir geçici sayfa oluştur ve resmi ekle
        temp_pdf = fitz.open()
        temp_page = temp_pdf.new_page(width=page.rect.width, height=page.rect.height)
        temp_page.insert_image(page.rect, stream=img_data)

        # Geçici sayfayı esas PDF'e ekle
        new_doc.insert_pdf(temp_pdf)

    return new_doc.tobytes()




def makale_sorgula(request):
    logs = None
    query = None
    reviews = []

    #Mesaj gönderme kontrolü
    if "mesaj_gonder" in request.POST:
        mesaj_icerik = request.POST.get("mesaj")
        if mesaj_icerik:
            Mesaj.objects.create(icerik=f"yazar - {mesaj_icerik}")
        Log.objects.create(
        tracking_number="Sistem",
        status="Yazar mesaj gönderdi",
        timestamp=datetime.now()
    )


    #Takip numarası sorgulama
    if request.method == "POST" and "tracking_number" in request.POST:
        query = request.POST.get("tracking_number")
        logs = Log.objects.filter(tracking_number=query).order_by("-timestamp")
        reviews = Review.objects.filter(article__tracking_number=query)

        

    mesajlar = Mesaj.objects.all().order_by("-zaman")

    return render(request, "makale_sorgula.html", {
        "logs": logs,
        "query": query,
        "mesajlar": mesajlar,
        "reviews": reviews  # gönderilen hakem yorumları
    })








def generate_tracking_number():
    """Benzersiz bir makale takip numarası oluşturur."""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))

def makale_yukle(request):
    if request.method == "POST":
        email = request.POST.get("email")
        pdf_file = request.FILES.get("pdf")

        # Email kontrolü (@gmail.com)
        if not email.endswith("@gmail.com"):
            return render(request, "makale_yukle.html", {"error": "Lütfen geçerli bir Gmail adresi girin!"})

        # PDF kontrolü (sadece .pdf uzantılı dosyalar)
        if not pdf_file.name.endswith(".pdf"):
            return render(request, "makale_yukle.html", {"error": "Lütfen yalnızca .pdf formatında dosya yükleyin!"})

        # PDF dosyasının adını başlık olarak kullan
        pdf_title = os.path.splitext(pdf_file.name)[0]  # Dosya uzantısını (.pdf) kaldır

        # Makale takip numarası oluştur
        tracking_number = generate_tracking_number()

        # Makaleyi veritabanına kaydet
        article = Article.objects.create(
            title=pdf_title,  # PDF dosyasının adı başlık olarak kullanılacak
            author_email=email,
            pdf_file=pdf_file,
            tracking_number=tracking_number,

        )

        Log.objects.create(
        tracking_number=article.tracking_number,
        status="Makale yüklendi",
        timestamp=datetime.now()
        )

        return render(request, "makale_yukle.html", {"success": f"Makaleniz başarıyla yüklendi! Takip numaranız: {tracking_number}"})

    return render(request, "makale_yukle.html")

import fitz
import re
from django.shortcuts import render, redirect, get_object_or_404
from django.core.files.base import ContentFile
import os
from django.views.decorators.csrf import csrf_exempt

def extract_emails(pdf_text):
    """Güçlendirilmiş email algılama"""
    pattern = r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
    emails = re.findall(pattern, pdf_text)
    return list(set(emails))  # Tekrarları kaldır

from django.core.files.base import ContentFile
import os

def apply_redactions(pdf_path, redact_list):
    """GÜÇLENDİRİLMİŞ sansürleme fonksiyonu"""
    doc = fitz.open(pdf_path)
    
    for page in doc:
        for word in redact_list:
            # ÖZEL DURUM: Email'ler için köşeli parantezleri de kapsa
            if "@" in word:
                word_clean = word.replace("[", "").replace("]", "")
                instances = page.search_for(word_clean)
            else:
                # Kelime sınırı kontrolü (tam eşleşme)
                instances = page.search_for(f' {word} ') or page.search_for(word)
            
            for inst in instances:
                # KAPALI KUTU oluştur (siyah dolgulu)
                annot = page.add_redact_annot(inst, fill=(0,0,0))
                annot.update()
        
        page.apply_redactions(images=True)  
    
    return doc.tobytes()

@csrf_exempt
def anonimlestir_pdf(request, makale_id):
    from .models import EncryptedWord  # Şifreli kelimeleri kaydetmek için

    if request.method == "POST":
        makale = get_object_or_404(Article, id=makale_id)
        pdf_text = extract_text_from_pdf(makale.pdf_file.path)

        # Gerekli bilgileri çıkar
        author_names = extract_authors_with_spacy(pdf_text)
        email_bilgisi = extract_emails(pdf_text)
        kurum_bilgisi = extract_institutions_with_spacy(pdf_text)

        # Seçilen bilgileri topla
        redact_words = []

        if "author" in request.POST.getlist("bilgiler"):
            redact_words.extend([w.strip() for w in author_names.split(",") if w.strip()])

        if "email" in request.POST.getlist("bilgiler"):
            redact_words.extend([w.strip(" []") for w in email_bilgisi if w.strip()])

        if "institution" in request.POST.getlist("bilgiler"):
            redact_words.extend([w.strip() for w in kurum_bilgisi.split(",") if w.strip()])

        # Orijinal PDF'ten yeni bir kopya oluştur
        original_path = makale.pdf_file.path
        doc = fitz.open(original_path)

        # Şifrelenmiş kelimeleri temizle (önceden varsa)
        EncryptedWord.objects.filter(article=makale).delete()

        # Her sayfada kelimeleri bul ve yıldızla değiştir
        for page in doc:
            for word in redact_words:
                if not word:
                    continue

                # Şifrele ve veritabanına kaydet
                encrypted = encrypt_word(word)
                EncryptedWord.objects.create(
                    article=makale,
                    original_word=word,
                    encrypted_word=encrypted
                )

                # Sayfa içeriğinde kelimeyi yıldızla değiştir
                text_instances = page.search_for(word)
                for inst in text_instances:
                    rect = fitz.Rect(inst)
                    font_size = 12
                    num_stars = len(word)
                    masked = "*" * num_stars

                    # Önce beyaz kutu çiz (arkadaki metni gizle)
                    page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))

                    # Sonra üstüne yıldızları yerleştir
                    page.insert_text(rect.tl, masked, fontsize=font_size, color=(0, 0, 0))


        # Yüzleri bulanıklaştır
        pdf_bytes = doc.tobytes()
        blurred = blur_faces_in_pdf(pdf_bytes)

        # Yeni dosyayı kaydet
        new_name = f"{os.path.splitext(makale.pdf_file.name)[0]}_review.pdf"
        makale.pdf_file_review.save(new_name, ContentFile(blurred))

        # Log kaydı
        Log.objects.create(
            tracking_number=makale.tracking_number,
            status="Makale anonimleştirildi",
            timestamp=datetime.now()
        )

        makale.is_anonymized = True
        makale.save()

        return redirect("makale_incele", makale_id=makale_id)