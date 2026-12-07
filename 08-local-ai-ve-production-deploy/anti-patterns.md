# 08 · Local AI ve Production Deploy — Anti-Patterns

## 1. Kuantizasyonu (Quantization) Eval Yapmadan Agresif Düşürmek
* **Belirti:** VRAM'e sığsın diye `Q2_K` veya çok agresif sıkıştırılmış modeli tool-calling ajanına vermek.
* **Neden Patlar?** Model normal sohbette makul görünse de JSON şemalarını ve araç argümanlarını ciddi oranda bozmaya başlar.
* **Doğru Çözüm:** Araç çağıran yerel ajanlarda genellikle en az `Q4_K_M` / `Q8_0` kullanın ve mutlaka tool-calling eval setiyle doğrulayın.

## 2. Eşzamanlılık (Concurrency) ve Kuyruk Limiti Koymamak
* **Belirti:** Tek GPU'lu yerel Ollama sunucusuna aynı anda 50 ajan isteği göndermek.
* **Neden Patlar?** GPU belleği (KV cache) dolar, yanıt süreleri 30+ saniyeye fırlar ve tüm istekler timeout olur.
* **Doğru Çözüm:** İstemci/gateway tarafında eşzamanlılık limiti (semaphore), öncelikli kuyruk ve backpressure uygulayın.

## 3. Tek Sağlayıcıya Bağımlı (Single Point of Failure) Mimari
* **Belirti:** Yalnızca tek bir bulut API sağlayıcısına doğrudan bağlı, fallback'siz üretim servisi.
* **Neden Patlar?** Sağlayıcı kesintisinde veya rate-limit anında tüm kurumsal otomasyon durur.
* **Doğru Çözüm:** OpenAI uyumlu ortak istemci soyutlaması + Circuit Breaker + ikincil sağlayıcı (veya yerel model) fallback'i kurun.

## 4. Prompt ve Model Sürümünü Canlıda Sessizce Değiştirmek
* **Belirti:** Veritabanında tutulan prompt'u veya `:latest` model etiketini test etmeden güncellemek.
* **Neden Patlar?** Üretimde regresyon çıktığında neyin değiştiği bilinemez ve geri dönüş (rollback) yapılamaz.
* **Doğru Çözüm:** Prompt'ları ve sabitlenmiş model sürümlerini Git'te tutun, canary (kademeli) dağıtım ve metrik tabanlı rollback uygulayın.
