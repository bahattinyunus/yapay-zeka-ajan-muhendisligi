# Proje 03 · Hibrit Multi-Agent Otomasyon Sistemi

Bu proje repodaki tüm modüllerin (01–08) mimari prensiplerini tek bir sistemde birleştirir:

* **Girdi Guardrail (Modül 07):** Prompt injection taraması ve PII maskeleme.
* **Hibrit Yönlendirici (Modül 08):** Gizlilik/karmaşıklık bazlı yerel SLM vs bulut LLM kararı.
* **Paralel Uzman İşçiler (Modül 05):** Analiz + Risk/Güvenlik işçileri aynı anda çalışır.
* **Denetçi (Critic) + Bütçe Koruması (Modül 05 & 07):** Kalite ve maliyet sınırlarını doğrular.
* **Observability (Modül 07):** Tüm akışın JSON trace özeti üretilir.

## Çalıştırma

```bash
python projeler/03-hibrit-multi-agent-otomasyon-sistemi/main.py
```
