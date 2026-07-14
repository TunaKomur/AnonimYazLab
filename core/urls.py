from django.urls import path, include
from documents.views import *
from django.contrib import admin
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', anasayfa, name='home'),
    path('upload/', makale_yukle, name='makale_yukle'),
    path('editor/', editor_sayfasi, name='editor_sayfasi'),  # Editör Sayfası
    path('hakem/', hakem_sayfasi, name='hakem_sayfasi'),  # Hakem Sayfası
    path('indir/<int:makale_id>/', makale_indir, name='makale_indir'),  # İndirme URL'si
    path('incele/<int:makale_id>/', makale_incele, name='makale_incele'),  # Makale İnceleme
    path('anonimlestir/<int:makale_id>/', anonimlestir_pdf, name='anonimlestir_pdf'),
    path("hakem-atama/<int:makale_id>/", hakem_atama, name="hakem_atama"),
    path("yorum-ekle/<int:review_id>/", yorum_ekle, name="yorum_ekle"),
    path("makale-sorgula/", makale_sorgula, name="makale_sorgula"),



]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)