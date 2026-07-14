from django.contrib import admin
from .models import Article, Review, Anonymization, Log, Mesaj, EncryptedWord

admin.site.register(Article)
admin.site.register(Review)
admin.site.register(Anonymization)
admin.site.register(Log)
admin.site.register(Mesaj)
admin.site.register(EncryptedWord)

