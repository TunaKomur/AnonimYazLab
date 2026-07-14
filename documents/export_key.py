def alan_atama_metinden(pdf_text):
    alanlar = {
        "Artificial Intelligence and Machine Learning": {
            "deep learning": "Neural Networks, Backpropagation, CNN, RNN, Transformer Models, Autoencoders, LSTM Model",
            "natural language processing": "Tokenization, Sentiment Analysis, Named Entity Recognition (NER), Word Embeddings, Text Classification",
            "computer vision": "Image Recognition, Object Detection, Feature Extraction, Convolutional Neural Networks (CNN), Image Segmentation",
            "generative ai": "GANs (Generative Adversarial Networks), Variational Autoencoders (VAE), Diffusion Models, Text-to-Image, Large Language Models (LLM)"
        },
        "Cybersecurity": {
            "network security": "Firewalls, Intrusion Detection Systems (IDS), Virtual Private Networks (VPN), Zero Trust Security, Threat Intelligence",
            "encryption algorithms": "AES, RSA, ECC (Elliptic Curve Cryptography), Hashing (SHA-256, MD5), Symmetric & Asymmetric Encryption",
            "authentication systems": "Multi-Factor Authentication (MFA), Biometric Authentication, OAuth, SAML, Password Hashing",
            "secure software development": "Secure Coding Practices, OWASP Top 10, Code Review, Static and Dynamic Analysis, DevSecOps"
        },
        "Big Data and Data Analytics": {
            "data mining": "Association Rule Learning, Clustering (K-Means, DBSCAN), Decision Trees, Feature Engineering",
            "time series analysis": "ARIMA, Exponential Smoothing, Seasonal Decomposition, Anomaly Detection, Forecasting Models",
            "data visualization": "Dashboarding, Business Intelligence (BI), Matplotlib, Tableau, Power BI, D3.js",
            "data processing systems": "MapReduce, Distributed Computing, Apache Hive, Apache Flink, In-Memory Processing"
        }
    }

    pdf_text_lower = pdf_text.lower()
    alan_skorlari = {}

    for ana_alan, konular in alanlar.items():
        skor = 0
        for konu, anahtarlar in konular.items():
            for kelime in anahtarlar.split(","):
                kelime = kelime.strip().lower()
                if kelime in pdf_text_lower:
                    skor += 1
        alan_skorlari[ana_alan] = skor

    # En yüksek skoru olan alanı bul
    en_iyi_alan = max(alan_skorlari, key=alan_skorlari.get)
    return en_iyi_alan if alan_skorlari[en_iyi_alan] > 0 else "Uncategorized"