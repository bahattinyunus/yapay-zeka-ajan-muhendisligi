# 05 · Multi-Agent Orduları — Anti-Patterns

## 1. Tek Ajanla Çözülecek İşi 5 Ajana Bölmek
* **Belirti:** Basit bir özetleme işini "Okuyucu Ajan → Özetleyici Ajan → Editör Ajan → Formatlayıcı Ajan" zincirine sokmak.
* **Neden Patlar?** Her görev devrinde bağlam kaybı, ek gecikme ve 4x maliyet oluşur; kalite artmak yerine düşer.
* **Doğru Çözüm:** Önce tek ajan + iyi araç tasarımı ile başlayın; yalnızca bağlam izolasyonu, paralellik veya bağımsız doğrulama gerektiğinde çoklu ajana geçin.

## 2. Serbest "Grup Sohbeti" (Unbounded Group Chat) Kurmak
* **Belirti:** 4 ajan kimin konuşacağına serbestçe karar verir; birbirlerine "Harika fikir!", "Teşekkürler, katılıyorum" diye yanıt yazarlar.
* **Neden Patlar?** Ajanlar sonsuz nezaket döngüsüne girer, görev tamamlanmaz ve token bütçesi erir.
* **Doğru Çözüm:** Deterministik akış grafiği (DAG / state machine) ve açık sonlandırma koşulları (`max_rounds`, `approved=True`) kullanın.

## 3. Handoff Sırasında Tüm Ham Geçmişi Kopyalamak
* **Belirti:** Orkestratör 20.000 tokenlik tüm geçmişi her alt işçiye aynen aktarır.
* **Neden Patlar?** İşçi ajanlar kendi görevleriyle ilgisiz gürültüye boğulur ve paralel çalışmanın maliyet avantajı kaybolur.
* **Doğru Çözüm:** Her işçi yalnızca kendi alt görevi için gereken sıkıştırılmış `HandoffPayload` ile başlatılır.

## 4. Global Bütçe Kilidi Olmadan Paralel İşçi Başlatmak
* **Belirti:** 10 paralel işçi kendi başına alt görevler açar, toplam harcama kontrol edilmez.
* **Neden Patlar?** Tek bir hatalı kullanıcı isteği yüzlerce LLM çağrısını paralel tetikleyebilir.
* **Doğru Çözüm:** Thread-safe bir `BudgetGuard` ile toplam token/maliyet ve maksimum alt görev derinliğini sınırlandırın.
