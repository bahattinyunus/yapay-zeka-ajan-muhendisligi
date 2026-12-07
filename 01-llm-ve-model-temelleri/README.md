# 01 · LLM ve Model Temelleri

Bir ajan sisteminin güvenilirliği, alt katmandaki dil modelinin sınırlarını (tokenizasyon, bağlam penceresi, örnekleme, yapılandırılmış çıktı ve araç çağrısı) doğru anlamakla başlar. Bu modül; "hangi modeli, hangi parametreyle, nerede kullanmalıyız?" sorusuna mühendislik perspektifiyle yanıt verir.

---

## 1. Tokenizasyon ve Bağlam Penceresi (Context Window)

Dil modelleri metni karakter veya kelime olarak değil **token** adı verilen alt-kelime parçacıklarıyla işler.

* **Türkçe Çarpanı:** Türkçe sondan eklemeli bir dil olduğu için aynı anlamsal içerik İngilizceye kıyasla genellikle **%30–%60 daha fazla token** tüketir. Bu durum doğrudan maliyeti, gecikmeyi (TTFT - Time To First Token) ve bağlam penceresi doluluk hızını etkiler.
* **Efektif Bağlam vs. İlan Edilen Bağlam:** Bir modelin `128K` token penceresi olması, 128K tokenin tamamında eşit doğrulukla akıl yürüttüğü anlamına gelmez (*Lost in the Middle* etkisi). Ajan döngülerinde bağlamı mümkün olduğunca **%30–%50 doluluk altında** tutmak kaliteyi belirgin biçimde korur.

```mermaid
flowchart LR
    A["Kullanıcı İsteği + Sistem Talimatı"] --> B["Tokenizasyon"]
    B --> C{"Bağlam Bütçesi\nKontrolü"}
    C -->|Uygun| D["Model Çıkarımı\n(TTFT + Decode)"]
    C -->|Aşım Riski| E["Özetleme / Kırpma\n(Modül 02)"]
    E --> D
    D --> F["Yapılandırılmış Çıktı\nveya Tool Call"]
```

---

## 2. Örnekleme Parametreleri (Sampling)

| Parametre | Ajan Sistemlerinde Önerilen Değer | Neden? |
| :--- | :--- | :--- |
| `temperature` | `0.0 – 0.2` (araç çağrısı, JSON, yönlendirme)<br>`0.5 – 0.7` (beyin fırtınası, metin sentezi) | Deterministik araç argümanları ve tekrarlanabilir testler için düşük sıcaklık gerekir. |
| `top_p` | `1.0` (temperature ile aynı anda agresif düşürmeyin) | İki parametreyi birlikte kısmak beklenmedik kelime kesilmelerine yol açar. |
| `max_tokens` | Görev bazlı üst sınır (örn. yönlendirici için `150`) | Sonsuz tekrar döngüsünde maliyet patlamasını önler. |

---

## 3. Yapılandırılmış Çıktı (Structured Output) ve Tool Calling

Ajanlar doğal dil değil, **sözleşme (contract)** konuşur. Serbest metni regex ile ayrıştırmak kırılgandır.

* **JSON Schema / Strict Mode:** Çıktı alanlarını tip, zorunlu alan ve enum kısıtlarıyla tanımlayın.
* **Doğrulama + Onarım Döngüsü:** Model şemaya uymayan bir çıktı üretirse, doğrulama hatasını modele geri besleyip (en fazla 1–2 deneme) düzeltmesini isteyin.
* **Tool Calling Tasarımı:** Araç açıklamaları modelin karar verme mekanizmasının parçasıdır; belirsiz açıklamalar yanlış araç seçimine neden olur.

---

## 4. Bulut API vs. Yerel (Local) Model Karşılaştırması

| Kriter | Bulut API (Örn. GPT-4o / Claude Sonnet) | Yerel Model (Örn. Qwen 2.5 7B–32B / Llama 3.1) |
| :--- | :--- | :--- |
| **Karmaşık Akıl Yürütme** | Çok yüksek | Orta–Yüksek (model boyutuna bağlı) |
| **Veri Gizliliği** | Üçüncü parti sunucu (DPA/ZDR gerekir) | %100 kurum içi / lokal |
| **Gecikme (TTFT)** | Ağ gecikmesi + yoğunluk dalgalanması | Donanım yeterliyse çok düşük ve öngörülebilir |
| **Maliyet Profili** | Token başına değişken maliyet | Sabit donanım/GPU maliyeti, marjinal token ~0 |
| **İdeal Ajan Rolü** | Planlayıcı, karmaşık kod/analiz, hakem | Sınıflandırıcı, router, PII maskeleme, ön özet |

---

## Çalışan Örnekler

* [`examples/01_token_ve_maliyet_hesaplayici.py`](examples/01_token_ve_maliyet_hesaplayici.py): Türkçe/İngilizce token tahmini, bağlam bütçesi analizi ve bulut vs yerel maliyet karşılaştırması.
* [`examples/02_structured_output_ve_tool_calling.py`](examples/02_structured_output_ve_tool_calling.py): Şema doğrulamalı structured output + otomatik onarım (retry) ve tool calling akışı.

## Yaygın Hatalar

Bu modüldeki saha hataları için [`anti-patterns.md`](anti-patterns.md) dosyasına bakın.
