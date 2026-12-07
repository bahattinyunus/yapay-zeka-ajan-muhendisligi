# 04 · Tek Ajan ve Araç Kullanımı

Tek bir ajanı "sohbet botu" olmaktan çıkaran şey, **hedefe ulaşana kadar gözlem → karar → araç çağrısı → değerlendirme döngüsünü** güvenle yürütebilmesidir.

---

## 1. ReAct vs. Plan-and-Execute

| Özellik | ReAct (Reason + Act) | Plan-and-Execute |
| :--- | :--- | :--- |
| **Çalışma Şekli** | Her adımda tek bir düşünce ve tek bir araç çağrısı üretir | Önce tüm adımların planını çıkarır, sonra sırayla uygular ve gerekirse yeniden planlar |
| **Avantajı** | Keşif gerektiren, belirsiz görevlerde esnektir | Uzun görevlerde yön kaybını azaltır; planlama güçlü modelle, yürütme ucuz modelle yapılabilir |
| **Riski** | Uzun görevlerde döngüye girme ve hedefi unutma | İlk plan hatalıysa replanning mekanizması yoksa yanlış yolda ilerler |

```mermaid
flowchart TD
    G["Hedef"] --> R["Düşün / Karar Ver (LLM)"]
    R -->|Araç Gerekli| V["Şema & Yetki Doğrulama"]
    V --> T["Araç Yürütme\n(Timeout + Retry)"]
    T --> O["Gözlem (Observation)"]
    O --> L{"Max Adım / Bütçe\nAşıldı mı?"}
    L -->|Hayır| R
    L -->|Evet| S["Güvenli Durdurma\n(Fallback Yanıt)"]
    R -->|Hedef Tamam| F["Nihai Yanıt"]
```

---

## 2. Güvenli Araç (Tool) Tasarım İlkeleri

1. **Sıkı Şema Doğrulaması:** Modelin ürettiği argümanları araç çalışmadan önce tip, aralık ve zorunlu alan açısından doğrulayın.
2. **İdempotentlik ve Yan Etki Etiketleme:** Salt okunur araçlar (`read_only`) otomatik çalışabilir; durum değiştiren araçlar (`write`, `delete`, `pay`) insan onayı (`requires_approval`) gerektirmelidir.
3. **Zaman Aşımı + Üstel Beklemeli Tekrar (Retry/Fallback):** Geçici ağ hatalarında sınırlı tekrar yapın; kalıcı hatalarda hatayı temiz ve yapılandırılmış biçimde ajana döndürün ki alternatif strateji seçebilsin.
4. **Döngü ve Bütçe Sınırı:** `max_steps` ve `max_budget_usd` olmadan hiçbir ajan döngüsü üretimde çalıştırılmamalıdır.

---

## Çalışan Örnekler

* [`examples/01_react_ajani.py`](examples/01_react_ajani.py): Araç kayıt defteri, şema doğrulama, retry/fallback, max-step koruması ve trace destekli ReAct ajanı.
* [`examples/02_plan_and_execute.py`](examples/02_plan_and_execute.py): Dinamik yeniden planlama (replanning) destekli Plan-and-Execute ajanı.

## Yaygın Hatalar

Bu modüldeki saha hataları için [`anti-patterns.md`](anti-patterns.md) dosyasına bakın.
