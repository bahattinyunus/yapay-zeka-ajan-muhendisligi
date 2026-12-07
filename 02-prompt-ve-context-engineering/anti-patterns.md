# 02 · Prompt ve Context Engineering — Anti-Patterns

## 1. "Duvar Gibi" Çelişkili Sistem Talimatı Yazmak
* **Belirti:** Her hata çıktığında sistem talimatına yeni bir "ASLA şunu yapma, HER ZAMAN bunu yap" kuralı eklemek; 3000 tokenlik çelişkili talimat yığını.
* **Neden Patlar?** Model öncelik sırasını kaybeder, kuralların yarısını görmezden gelir ve her API çağrısında gereksiz giriş tokeni ödenir.
* **Doğru Çözüm:** Kuralları az, net ve hiyerarşik tutun; iş mantığı kısıtlarını prompt yerine deterministik kod (validatör/guardrail) ile uygulayın.

## 2. Ham Araç Çıktılarını Filtrelemeden Geçmişe Eklemek
* **Belirti:** Web kazıma (scraping) veya SQL sorgusundan dönen 20.000 karakterlik ham çıktıyı doğrudan `tool` mesajı olarak bağlama basmak.
* **Neden Patlar?** Tek bir araç çağrısı tüm bağlam bütçesini tüketir ve sonraki adımlarda modelin muhakeme kalitesini çökertir.
* **Doğru Çözüm:** Araç katmanında projeksiyon (sadece gerekli kolonlar/alanlar) ve karakter/token kırpma uygulayın; tam çıktıyı gerekirse bir dosya/store'a yazıp sadece özet + referans ID döndürün.

## 3. Dinamik Zaman Damgasını Sistem Talimatının En Başına Koymak
* **Belirti:** `Şu anki saat: 14:53:12` bilgisini sistem prompt'unun ilk satırına koymak.
* **Neden Patlar?** Sağlayıcı tarafındaki **Prompt Cache** önek (prefix) eşleşmesini her saniye bozar; hem gecikme hem maliyet artar.
* **Doğru Çözüm:** Statik talimat ve araç şemalarını önekte sabit tutun, dinamik zaman/oturum bilgilerini son kullanıcı mesajına veya dinamik bloğa yerleştirin.

## 4. Bağlam Taşmasını Hata Alınca Fark Etmek
* **Belirti:** `context_length_exceeded` hatası gelene kadar geçmişi büyütmek.
* **Neden Patlar?** Görev ortasında çöken ajan, o ana kadar harcanan tüm adımları ve maliyeti boşa çıkarır.
* **Doğru Çözüm:** Her LLM çağrısından önce proaktif token bütçesi ölçümü yapın ve eşik aşıldığında otomatik sıkıştırma (compaction) tetikleyin.
