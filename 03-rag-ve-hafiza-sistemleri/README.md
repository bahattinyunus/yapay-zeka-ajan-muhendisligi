# 03 · RAG ve Hafıza Sistemleri

Ajanlar yalnızca eğitim verisindeki statik bilgiyle değil, **güncel kurumsal dokümanlarla (RAG)** ve **oturumlar arası biriken deneyimle (Hafıza / Memory)** çalışır. Bu modül, üretimde gerçekten isabetli çalışan hibrit erişim (retrieval) ve katmanlı hafıza mimarilerini inceler.

---

## 1. Chunking, Hibrit Arama ve Reranking

Salt vektör araması (dense retrieval) hata kodları, dosya adları, ürün SKU'ları veya tam terim eşleşmelerinde zayıftır. Salt anahtar kelime araması (BM25) ise eşanlamlı ve kavramsal soruları kaçırır.

**Üretim Standardı — Hibrit Arama + RRF + Reranking:**
1. **Yapısal Chunking:** Sabit karakter kesmek yerine başlık/paragraf sınırlarını koru ve %10–%20 örtüşme (overlap) bırak.
2. **İki Kollu Arama:** BM25 (sözcüksel) + Vektör Benzerliği (anlamsal) sonuçlarını birlikte getir.
3. **Reciprocal Rank Fusion (RRF):** Farklı ölçeklerdeki skorları sıra bazlı birleştir:
   $$\text{RRF}(d) = \sum_{r} \frac{1}{k + \text{rank}_r(d)}$$
4. **Reranking:** İlk 20–30 adayı çapraz kodlayıcı (cross-encoder) veya hafif yerel reranker ile ilk 3–5'e indir.

```mermaid
flowchart LR
    Q["Kullanıcı / Ajan Sorgusu"] --> BM25["BM25 (Anahtar Kelime)"]
    Q --> VEC["Vektör Arama (Anlamsal)"]
    BM25 --> RRF["RRF Birleştirme"]
    VEC --> RRF
    RRF --> RR["Reranker\n(Top-K Seçimi)"]
    RR --> CTX["Ajan Bağlamına Enjeksiyon"]
```

---

## 2. Ajan Hafıza Katmanları

| Hafıza Türü | Ömür | Ne Tutar? | Örnek Depolama |
| :--- | :--- | :--- | :--- |
| **Çalışma Belleği (Working Memory)** | Tek görev / oturum | Aktif plan, ara bulgular, bağlam penceresi | Bellek içi `state` nesnesi |
| **Epizodik Hafıza (Episodic)** | Oturumlar arası | "Geçen hafta X hatasını Y yamasıyla çözdük" | Zaman damgalı JSON / SQLite / Vektör |
| **Semantik Hafıza (Semantic)** | Uzun ömürlü | Kullanıcı tercihleri, sistem mimarisi gerçekleri | Key-Value + Vektör indeksi |
| **Prosedürel Hafıza (Procedural)** | Uzun ömürlü | Kanıtlanmış iş akışları, skill/prompt şablonları | Versiyonlu dokümanlar / repo |

---

## Çalışan Örnekler

* [`examples/01_hibrit_rag_ve_rerank.py`](examples/01_hibrit_rag_ve_rerank.py): Örtüşmeli chunking, BM25 + kosinüs benzerliği, Reciprocal Rank Fusion (RRF) ve reranking.
* [`examples/02_ajan_hafiza_sistemi.py`](examples/02_ajan_hafiza_sistemi.py): Çalışma belleği + oturumlar arası kalıcı (JSON) epizodik/semantik hafıza.

## Yaygın Hatalar

Bu modüldeki saha hataları için [`anti-patterns.md`](anti-patterns.md) dosyasına bakın.
