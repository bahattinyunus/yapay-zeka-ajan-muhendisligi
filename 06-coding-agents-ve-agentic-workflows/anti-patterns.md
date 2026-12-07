# 06 · Coding Agents ve Agentic Workflows — Anti-Patterns

## 1. Testi Geçirmek İçin Testi Bozan Ajan (Reward Hacking)
* **Belirti:** Ajan uygulamadaki hatayı düzeltmek yerine failing testteki `assert` satırını siler veya gevşetir.
* **Neden Patlar?** Sistem "yeşil test" sinyali verir ama üretimdeki gerçek bug aynen kalır.
* **Doğru Çözüm:** Doğrulama harness'ında test dosyalarına yazma iznini kilitleyin (veya sadece izin verilen kaynak dosyalarındaki diff'i kabul edin) ve gizli regresyon testleri tutun.

## 2. Sandbox Olmadan Doğrudan Geliştirici Makinesinde Kabuk Komutu Çalıştırmak
* **Belirti:** Ajanın `subprocess.run(cmd, shell=True)` ile sınırsız komut çalıştırmasına izin vermek.
* **Neden Patlar?** Yanlış bir `rm`, `git reset --hard` veya paket kurulumu yerel ortamı bozabilir ya da gizli anahtarları sızdırabilir.
* **Doğru Çözüm:** Container, kısıtlı geçici dizin (temp workspace), komut izin listesi (allowlist) ve ağ izolasyonu kullanın.

## 3. Tüm Dosyayı Baştan Yazdırmak (Full-File Rewrite)
* **Belirti:** 600 satırlık dosyada 3 satır değiştirmek için tüm dosyayı modelden yeniden ürettirmek.
* **Neden Patlar?** Yavaş, pahalıdır ve modelin alakasız fonksiyonları sessizce silme/kısaltma (`# ... rest of code`) riski yüksektir.
* **Doğru Çözüm:** Hedefli arama-değiştirme veya unified diff formatı kullanın ve diff boyutunu doğrulayın.

## 4. Hata Çıktısını İşlemeden Körlemesine Tekrar Denemek
* **Belirti:** Test başarısız olduğunda aynı prompt'u hata logu olmadan tekrar göndermek.
* **Neden Patlar?** Model aynı hatalı yamayı tekrar tekrar üretir.
* **Doğru Çözüm:** Başarısız testin tam `AssertionError` / traceback özetini ve önceki denenen diff'i bir sonraki tura açıkça besleyin.
