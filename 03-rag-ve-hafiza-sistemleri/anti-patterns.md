# 03 · RAG ve Hafıza Sistemleri — Anti-Patterns

## 1. Yalnızca Vektör Aramasına Güvenmek
* **Belirti:** Kullanıcı `ERR_CONN_REFUSED_502` veya `invoice_id=99412` sorduğunda sistem tamamen alakasız kavramsal paragraflar getirir.
* **Neden Patlar?** Embedding modelleri nadir teknik kodları ve sayısal kimlikleri tam eşleştiremez.
* **Doğru Çözüm:** BM25 + vektör aramasını RRF ile birleştiren hibrit arama ve metadata filtrelemesi kullanın.

## 2. Chunk'ları Kaynak ve Başlık Bağlamından Koparmak
* **Belirti:** Dokümandan rastgele 500 karakterlik parça kesilir; "Bu değer 30 saniyedir" cümlesinin hangi servise ait olduğu kaybolur.
* **Neden Patlar?** Model doğru paragrafı bulsa bile hangi sisteme ait olduğunu bilmediği için halüsinasyonla doldurur.
* **Doğru Çözüm:** Her chunk'a kaynak dosya adı, üst başlık yolu (breadcrumb) ve tarih metadata'sını ön ek olarak ekleyin (Contextual Retrieval).

## 3. Hafızaya Her Şeyi Yazıp Hiç Unutmamak
* **Belirti:** Ajanın her sohbet cümlesi kalıcı hafızaya kaydedilir, eski/çelişkili bilgiler temizlenmez.
* **Neden Patlar?** Aylar sonra ajan eski ve geçersiz tercihlerle güncel talimatları karıştırır (memory poisoning / staleness).
* **Doğru Çözüm:** Hafızaya yazmadan önce önem filtresi uygulayın, zaman aşımı (TTL) veya güncelleme/çakışma çözümü (upsert) mekanizması kurun.

## 4. Retrieval Kalitesini Ölçmeden Prompt İle Oynamak
* **Belirti:** RAG yanlış cevap verdiğinde sürekli sistem prompt'u değiştirilir, ancak aranan doğru parça zaten ilk 5 sonuçta bile yoktur.
* **Neden Patlar?** Erişim (retrieval) hatasını üretim (generation) katmanında çözmeye çalışmak boşa kürek çekmektir.
* **Doğru Çözüm:** Retrieval metriklerini (`Recall@K`, `MRR`) üretim kalitesinden ayrı ölçün.
