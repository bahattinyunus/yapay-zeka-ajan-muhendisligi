# 05 · Multi-Agent Orduları

Her problem çoklu ajan (multi-agent) gerektirmez. Ancak görev **farklı araç setleri**, **paralel alt işler**, **bağlam izolasyonu** veya **bağımsız denetim (critic/reviewer)** gerektirdiğinde tek bir dev ajan yerine uzmanlaşmış ajan topolojileri belirgin üstünlük sağlar.

---

## 1. Başlıca Multi-Agent Topolojileri

| Topoloji | Nasıl Çalışır? | Ne Zaman Seçilir? |
| :--- | :--- | :--- |
| **Orkestratör–İşçi (Orchestrator–Worker)** | Ana ajan görevi alt görevlere böler, uzman işçilere dağıtır ve sonuçları sentezler | Araştırma + kodlama + doğrulama gibi ayrıştırılabilir iş akışları |
| **Paralel Fan-Out / Fan-In** | Bağımsız alt görevler aynı anda koşar, sonuçlar tek noktada birleştirilir | Çoklu doküman analizi, çoklu servis sağlık taraması |
| **Denetçi / Eleştirmen (Critic / Reviewer)** | Üretici ajan çıktı verir, ayrı bağlamdaki denetçi kalite/güvenlik kriterleriyle değerlendirir | Kod inceleme, hukuki/finansal uyum kontrolü, yüksek riskli üretim |
| **Hiyerarşik** | Üst orkestratör, alt orkestratörleri (takım liderlerini) yönetir | Çok büyük repo veya çok departmanlı kurumsal otomasyonlar |

```mermaid
flowchart TD
    U["Görev"] --> O["Orkestratör Ajan"]
    O --> W1["İşçi 1: Araştırma"]
    O --> W2["İşçi 2: Mimari Analiz"]
    W1 --> S["Paylaşılan State + Bütçe Kontrolü"]
    W2 --> S
    S --> C{"Denetçi (Critic)\nOnayladı mı?"}
    C -->|Revizyon Gerekli & Tur < Max| O
    C -->|Onaylandı| F["Nihai Çıktı"]
```

---

## 2. Üretimde Kritik Multi-Agent Mekanizmaları

1. **Yapılandırılmış Görev Devri (Handoff):** Ajanlar birbirine tüm sohbet geçmişini değil, yalnızca açık şemalı bir `HandoffPayload` (hedef, kısıtlar, kanıtlar, beklenen çıktı) aktarır.
2. **Paylaşılan Durum (Shared State):** Tek doğruluk kaynağı (single source of truth) olan versiyonlu bir durum nesnesi kullanılır.
3. **Sonsuz Döngü ve Ping-Pong Koruması:** Üretici ↔ Denetçi arasında maksimum revizyon turu (`max_rounds`) kesin olarak sınırlandırılır.
4. **Global Token ve Maliyet Bütçesi:** Tüm işçilerin toplam harcaması tek bir `BudgetGuard` üzerinden takip edilir.

---

## Çalışan Örnekler

* [`examples/01_orkestrator_isci_ve_denetci.py`](examples/01_orkestrator_isci_ve_denetci.py): Paralel işçi yürütme (`ThreadPoolExecutor`), paylaşılan durum, denetçi (critic) revizyon döngüsü ve global bütçe koruması.

## Yaygın Hatalar

Bu modüldeki saha hataları için [`anti-patterns.md`](anti-patterns.md) dosyasına bakın.
