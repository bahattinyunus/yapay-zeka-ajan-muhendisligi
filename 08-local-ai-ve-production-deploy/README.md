# 08 · Local AI ve Production Deploy

Bir ajan sistemini laboratuvardan canlı üretime (production) taşırken en kritik mimari karar, **hangi iş yükünün yerel (local) modelde, hangisinin bulut API'de çalışacağı** ve sistemin yüksek trafik / kesinti altında nasıl ayakta kalacağıdır.

---

## 1. Yerel Çıkarım (Local Inference) Motorları

| Motor | Güçlü Yönü | Tipik Kullanım |
| :--- | :--- | :--- |
| **Ollama** | Tek komutla kurulum, OpenAI uyumlu `/v1` API, geliştirici dostu | Yerel geliştirme, edge/masaüstü ajanlar, küçük ekipler |
| **vLLM** | PagedAttention, continuous batching, yüksek eşzamanlılık (throughput) | Çok kullanıcılı üretim GPU sunucuları |
| **llama.cpp / SGLang** | GGUF kuantizasyon (Q4/Q8), CPU+GPU hibrit çalıştırma, hızlı prefix caching | Düşük maliyetli sunucular ve karma ajan iş yükleri |

---

## 2. Hibrit Model Yönlendirme (Model Routing) + Circuit Breaker

Tüm istekleri tek bir modele göndermek yerine bir **Hibrit Router** kullanın:

```mermaid
flowchart TD
    R["Gelen İstek"] --> P{"Gizli / PII\nİçeriyor mu?"}
    P -->|Evet| L["Yerel SLM (Ollama/vLLM)\n%100 Kurum İçi"]
    P -->|Hayır| C{"Karmaşıklık\nSkoru"}
    C -->|Düşük/Orta| L
    C -->|Yüksek| CL["Bulut API (Frontier)"]
    L -->|Servis Hatası / Circuit Open| FB["Fallback / Kuyruk"]
    CL -->|Rate Limit / 5xx| FB
```

* **Circuit Breaker:** Bir sağlayıcı art arda $N$ kez hata verdiğinde devre açılır, trafik otomatik olarak sağlıklı yedek sağlayıcıya yönlenir.
* **Sürümleme ve Geri Dönüş (Rollback):** Prompt şablonları, araç şemaları ve model kimlikleri kodla birlikte versiyonlanır; metrik bozulduğunda tek adımda önceki sürüme dönülür.

---

## Çalışan Örnekler

* [`examples/01_hibrit_model_router.py`](examples/01_hibrit_model_router.py): Gizlilik + karmaşıklık tabanlı hibrit model yönlendiricisi, circuit breaker ve otomatik fallback.

## Yaygın Hatalar

Bu modüldeki saha hataları için [`anti-patterns.md`](anti-patterns.md) dosyasına bakın.
