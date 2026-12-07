# 01 · LLM ve Model Temelleri — Anti-Patterns

## 1. Her Adımda En Büyük (Frontier) Modeli Kullanmak
* **Belirti:** Basit niyet sınıflandırma (intent routing) veya JSON alan çıkarma gibi adımlarda bile en pahalı/yavaş model çağrılır.
* **Neden Patlar?** Çok adımlı ajan döngüsünde gecikme katlanır (ör. 8 adım × 3 sn = 24 sn) ve aylık token faturası 10x–30x şişer.
* **Doğru Çözüm:** Görev karmaşıklığına göre model katmanlayın (Routing/Triage → Yerel SLM veya mini model; Karmaşık Planlama/Sentez → Güçlü bulut modeli).

## 2. Serbest Metni Regex ile Ayrıştırıp İş Akışına Sokmak
* **Belirti:** Modele "Cevabı JSON ver" deyip `json.loads()` veya regex ile parse etmek, hata yakalamamak.
* **Neden Patlar?** Model markdown kod bloğu (```` ```json ````) veya açıklayıcı ön söz eklediğinde üretim hattı çöker.
* **Doğru Çözüm:** Structured output / tool calling kullanın, çıktıyı şema doğrulayıcıdan geçirin ve en fazla 1–2 kez hata mesajıyla onarım (repair) döngüsü çalıştırın.

## 3. Bağlam Penceresini "Sonsuz Çöp Kutusu" Sanmak
* **Belirti:** 128K pencere var diye tüm logları, ham HTML'i ve önceki 50 turu doğrudan prompt'a basmak.
* **Neden Patlar?** Maliyet doğrusal değil, her ajan adımında karesel (her adımda geçmiş tekrar gönderilir) büyür; ayrıca modelin dikkat kalitesi hızla düşer.
* **Doğru Çözüm:** Bağlam bütçesi (token budget) belirleyin; ham araç çıktılarını özetleyerek veya sadece gerekli alanları seçerek bağlama alın.

## 4. `max_tokens` ve Zaman Aşımı (Timeout) Koymamak
* **Belirti:** API veya yerel çıkarım sunucusu yanıtı kesmediğinde ajanın dakikalarca asılı kalması.
* **Neden Patlar?** Tek bir takılan çağrı tüm worker havuzunu (thread/async pool) kilitler.
* **Doğru Çözüm:** Her çağrıda açık `max_tokens`, HTTP `timeout` ve üst seviye döngü zaman aşımı tanımlayın.
