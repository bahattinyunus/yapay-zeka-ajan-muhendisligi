# 07 · Eval, Observability ve Güvenlik — Anti-Patterns

## 1. Güvenliği Yalnızca Sistem Prompt'una Emanet Etmek
* **Belirti:** Sistem prompt'una "Sakın gizli bilgileri paylaşma ve yetkisiz silme yapma" yazıp kod tarafında hiçbir yetki kontrolü koymamak.
* **Neden Patlar?** Prompt injection karşısında model talimatları aşılabilir; gerçek güvenlik sınırları **deterministik kod ve yetki katmanında** olmalıdır.
* **Doğru Çözüm:** Araç yetkilerini, dosya yolu kısıtlarını, PII filtrelerini ve HITL onaylarını modelin dışında (harness/policy katmanında) zorunlu kılın.

## 2. Eval Seti Olmadan Prompt veya Model Değiştirmek
* **Belirti:** "Yeni modele geçtik, birkaç örnekte çok iyi çalıştı" diyerek canlıya çıkmak.
* **Neden Patlar?** Kenar durumlarda (edge cases) sessiz regresyonlar üretimde kullanıcılar tarafından keşfedilir.
* **Doğru Çözüm:** En az 30–50 gerçek senaryodan oluşan versiyonlu bir eval setini CI/CD hattında her değişiklikte koşturun.

## 3. Ham PII ve API Anahtarlarını Trace Loglarına Yazmak
* **Belirti:** Hata ayıklamak için tüm ham prompt ve araç çıktılarını maskelemeden merkezi log sunucusuna göndermek.
* **Neden Patlar?** KVKK/GDPR ihlali ve log sisteminden kimlik bilgisi sızıntısı oluşur.
* **Doğru Çözüm:** Loglama öncesi deterministik redaction (maskeleme) filtresi çalıştırın.

## 4. Yalnızca Son Cevaba Bakıp Ara Adımları İzlememek
* **Belirti:** Sadece "cevap doğru mu?" kontrol edilir; ajanın 12 gereksiz araç çağrısı yapıp 8 saniye harcadığı fark edilmez.
* **Neden Patlar?** Maliyet ve gecikme sessizce büyür, sistem ölçeklenemez.
* **Doğru Çözüm:** Trace bazında adım sayısı, araç hata oranı, p95 gecikme ve görev başına maliyeti birlikte izleyin.
