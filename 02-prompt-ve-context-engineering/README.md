# 02 · Prompt ve Context Engineering

Prompt engineering tek seferlik mesajı güzelleştirmekse, **Context Engineering** çok adımlı bir ajan çalışırken modelin bağlam penceresine *her adımda tam olarak hangi bilginin, hangi formatta ve hangi sırayla* gireceğini yönetme mühendisliğidir.

---

## 1. Sistem Talimatı (System Prompt) Mimarisi

İyi bir ajan sistem talimatı dört net katmandan oluşur:

1. **Rol ve Amaç:** Ajanın sorumluluk sınırı ("Ne yapar, ne yapmaz?").
2. **Araç Kullanım Kuralları:** Hangi durumda hangi araç çağrılır, ne zaman durulur?
3. **Çıktı Sözleşmesi:** Beklenen format, dil, kaynak gösterimi.
4. **Güvenlik ve Sınırlar:** Yetkisiz eylemler, veri gizliliği, belirsizlik durumunda kullanıcıya sorma kuralı.

---

## 2. Context Rot (Bağlam Çürümesi) ve Bağlam Şişmesi

Uzun ajan döngülerinde bağlam penceresi şu nedenlerle bozulur:

* **Ham Araç Çıktısı Kirliliği:** 500 satırlık JSON/HTML cevabını olduğu gibi geçmişe eklemek.
* **Çelişkili Ara Adımlar:** Önceki başarısız denemelerin ve eski planların yeni kararla karışması.
* **Dikkat Seyrelmesi:** Sistem talimatındaki kritik kuralların binlerce tokenlik geçmiş altında unutulması.

```mermaid
flowchart TD
    A["Yeni Mesaj / Araç Çıktısı"] --> B{"Toplam Token\n> Eşik Değer?"}
    B -->|Hayır| C["Bağlama Ekle"]
    B -->|Evet| D["Eski Turları Sıkıştır\n(Compaction / Summary)"]
    D --> E["Sistem Talimatı +\nÖzet + Son N Tur"]
    E --> C
```

---

## 3. Pratik Context Engineering Teknikleri

| Teknik | Ne Zaman Kullanılır? | Etkisi |
| :--- | :--- | :--- |
| **Sliding Window + Compaction** | Uzun sohbet veya 10+ adımlı ajan koşusu | Eski adımlar tek bir yapılandırılmış özete indirgenir, son N tur ham korunur. |
| **Tool Output Truncation & Projection** | Büyük API/dosya/arama sonuçları | Sadece ilgili alanlar seçilir, uzun metinler baş/son korunarak kırpılır. |
| **Scratchpad / State Dışsallaştırma** | Çok adımlı planlama | Çalışma durumu sohbet geçmişi yerine yapılandırılmış bir `state` nesnesinde tutulur. |
| **Prompt Caching Uyumlu Sıralama** | Yüksek hacimli üretim ajanları | Statik sistem talimatı ve araç tanımları en başta sabit tutulur; dinamik içerik sona eklenir. |

---

## Çalışan Örnekler

* [`examples/01_context_window_manager.py`](examples/01_context_window_manager.py): Token bütçeli, otomatik sıkıştırma (compaction) ve araç çıktısı kırpma destekli bağlam yöneticisi.

## Yaygın Hatalar

Bu modüldeki saha hataları için [`anti-patterns.md`](anti-patterns.md) dosyasına bakın.
