# 04 · Tek Ajan ve Araç Kullanımı — Anti-Patterns

## 1. Tek Ajana 40+ Araç Vermek
* **Belirti:** Sistemdeki tüm REST API uç noktaları tek bir ajanın `tools` listesine eklenir.
* **Neden Patlar?** Araç şemaları bağlam penceresinin yarısını tüketir; model benzer isimli araçları karıştırır ve yanlış araç çağırma oranı fırlar.
* **Doğru Çözüm:** Araç sayısını ajan başına **5–10** ile sınırlayın; daha fazlası gerekiyorsa görev bazlı alt ajanlara bölün veya dinamik araç seçimi (tool retrieval) kullanın.

## 2. Araç Hatalarını Yutmak veya Ham Stack Trace Basmak
* **Belirti:** Araç hata verince ya boş string döner ya da 150 satırlık Python traceback'i modele gönderilir.
* **Neden Patlar?** Boş yanıt ajanın aynı hatalı çağrıyı sonsuza dek tekrarlamasına, ham traceback ise bağlam kirliliğine ve güvenlik sızıntısına yol açar.
* **Doğru Çözüm:** Yapılandırılmış ve eyleme geçirilebilir hata mesajı döndürün: `{"error": "invalid_argument", "message": "limit 1-50 arasında olmalıdır"}`.

## 3. Maksimum Adım (Max Steps) ve Tekrar Algılayıcı Koymamak
* **Belirti:** `while not done:` döngüsü üst sınır olmadan çalışır.
* **Neden Patlar?** Ajan iki araç arasında takıldığında dakikalarca çağrı yapıp kredi limitini tüketebilir.
* **Doğru Çözüm:** `max_steps` sınırı ve aynı `(tool_name, args)` çağrısının arka arkaya tekrarlanmasını engelleyen döngü kırıcı (loop detector) ekleyin.

## 4. Yan Etkili Araçlara Onay Kapısı Koymamak
* **Belirti:** E-posta gönderen, veritabanında `DELETE` çalıştıran veya PR merge eden araçlar doğrudan otomatik yürütülür.
* **Neden Patlar?** Tek bir halüsinasyon veya prompt injection geri dönüşü olmayan veri kaybına yol açar.
* **Doğru Çözüm:** Yıkıcı veya dış dünyaya açık araçları `requires_approval=True` ile işaretleyip Human-in-the-Loop (HITL) akışına bağlayın.
