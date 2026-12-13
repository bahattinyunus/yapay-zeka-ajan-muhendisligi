# Yapay Zeka Ajan Mühendisliği (`yapay-zeka-ajan-muhendisligi`)

Tek seferlik prompt-yanıt yaklaşımlarından **hedef odaklı, araç kullanan, kendi kendini denetleyen ajan ve çoklu ajan (multi-agent) sistemlerine** geçişi ele alan açık kaynaklı eğitim ve mühendislik rehberi.

Bu repo; bir "link koleksiyonu" veya yalnızca framework tanıtımı olmak yerine, sahada çalışan ya da bu alanda derinleşmek isteyen yazılımcılar için **mimari kararları, hibrit (API + yerel/local) çalışma modellerini, çalışan örnekleri ve yaygın hataları (anti-pattern'leri)** bir araya getirir.

---

## Temel Yaklaşım ve Mühendislik Prensipleri

* **Mimari Öncelikli Öğrenme:** Her kavramda yalnızca "nasıl çağrılır" sorusu değil; "neden bu desen seçildi, gecikme/maliyet etkisi nedir, nerede ve nasıl patlar?" soruları yanıtlanır.
* **Hibrit Çalışma Modeli (Bulut/API + Yerel/Local):** Karmaşık akıl yürütme ve geniş bağlam gerektiren ana/orkestratör ajanlarda bulut API'leri; yüksek frekanslı yönlendirme, veri gizliliği, düşük gecikme ve maliyet kırma adımlarında ise yerel modeller (SLM/LLM) birlikte değerlendirilir.
* **Korumalı Çalışma Ortamı (Sandbox & Guardrails):** Ajanların terminal komutu çalıştırma, dosya düzenleme, ağ/API çağrısı yapma ve kod yürütme yetkileri; izole ortamlar, yetki sınırları, döngü/bütçe limitleri ve insan onayı (human-in-the-loop) mekanizmalarıyla kontrol altına alınır.
* **Ölçülebilirlik ve Güvenilirlik:** Ajan sistemleri sezgisel deneme-yanılma yerine eval setleri, adım bazlı izleme (tracing), maliyet/gecikme metrikleri ve hata analizleriyle geliştirilir.
* **Sıfır Sürtünme ile Çalıştırılabilirlik:** Tüm kod örnekleri ve uçtan uca projeler hem gerçek bulut/yerel (OpenAI uyumlu API / Ollama) modellerle hem de API anahtarı gerektirmeyen deterministik **mock/çevrimdışı (offline)** modda doğrudan çalıştırılabilir.

---

## Dizin ve Modül Yapısı

```text
yapay-zeka-ajan-muhendisligi/
├── README.md
├── LICENSE
├── .env.example
├── .gitignore
├── requirements.txt
├── pyproject.toml
├── common/                                     # Hibrit LLM istemcisi, tracing ve ortak tipler
├── tests/                                      # Tüm örnek ve projeler için otomatik doğrulama testleri
├── 01-llm-ve-model-temelleri/
│   ├── README.md
│   ├── examples/
│   └── anti-patterns.md
├── 02-prompt-ve-context-engineering/
│   ├── README.md
│   ├── examples/
│   └── anti-patterns.md
├── 03-rag-ve-hafiza-sistemleri/
│   ├── README.md
│   ├── examples/
│   └── anti-patterns.md
├── 04-tek-ajan-ve-arac-kullanimi/
│   ├── README.md
│   ├── examples/
│   └── anti-patterns.md
├── 05-multi-agent-ordulari/
│   ├── README.md
│   ├── examples/
│   └── anti-patterns.md
├── 06-coding-agents-ve-agentic-workflows/
│   ├── README.md
│   ├── examples/
│   └── anti-patterns.md
├── 07-eval-observability-ve-guvenlik/
│   ├── README.md
│   ├── examples/
│   └── anti-patterns.md
├── 08-local-ai-ve-production-deploy/
│   ├── README.md
│   ├── examples/
│   └── anti-patterns.md
└── projeler/
    ├── 01-arac-destekli-arastirma-ajani/
    ├── 02-test-ve-diff-ureten-kodlama-ajani/
    └── 03-hibrit-multi-agent-otomasyon-sistemi/
```

---

## Modül Özeti

| # | Modül | Odak Alanı | Dokümanlar |
| :-: | :--- | :--- | :--- |
| **01** | **LLM ve Model Temelleri** | Tokenizasyon, bağlam penceresi, örnekleme, structured output, tool calling ve Bulut vs Yerel karşılaştırması | [Rehber](01-llm-ve-model-temelleri/README.md) · [Anti-Patterns](01-llm-ve-model-temelleri/anti-patterns.md) |
| **02** | **Prompt ve Context Engineering** | Sistem talimatı hiyerarşisi, bağlam temizliği, sıkıştırma (compaction) ve context rot önleme | [Rehber](02-prompt-ve-context-engineering/README.md) · [Anti-Patterns](02-prompt-ve-context-engineering/anti-patterns.md) |
| **03** | **RAG ve Hafıza Sistemleri** | Chunking, hibrit arama (BM25 + vektör + RRF), reranking, çalışma belleği ve kalıcı hafıza | [Rehber](03-rag-ve-hafiza-sistemleri/README.md) · [Anti-Patterns](03-rag-ve-hafiza-sistemleri/anti-patterns.md) |
| **04** | **Tek Ajan ve Araç Kullanımı** | ReAct ve Plan-and-Execute döngüleri, güvenli araç şeması, timeout, retry/fallback | [Rehber](04-tek-ajan-ve-arac-kullanimi/README.md) · [Anti-Patterns](04-tek-ajan-ve-arac-kullanimi/anti-patterns.md) |
| **05** | **Multi-Agent Orduları** | Orkestratör-işçi, hiyerarşik, paralel ve denetçi/eleştirmen topolojileri, handoff ve bütçe kontrolü | [Rehber](05-multi-agent-ordulari/README.md) · [Anti-Patterns](05-multi-agent-ordulari/anti-patterns.md) |
| **06** | **Coding Agents ve Agentic Workflows** | Kod tabanında gezinme, test çalıştırma, patch/diff üretme, sandbox ve self-healing harness | [Rehber](06-coding-agents-ve-agentic-workflows/README.md) · [Anti-Patterns](06-coding-agents-ve-agentic-workflows/anti-patterns.md) |
| **07** | **Eval, Observability ve Güvenlik** | Eval setleri, tracing, maliyet/gecikme takibi, prompt injection, PII ve HITL guardrails | [Rehber](07-eval-observability-ve-guvenlik/README.md) · [Anti-Patterns](07-eval-observability-ve-guvenlik/anti-patterns.md) |
| **08** | **Local AI ve Production Deploy** | Yerel çıkarım (Ollama/vLLM), hibrit model yönlendirme, circuit breaker, kuyruk ve operasyon | [Rehber](08-local-ai-ve-production-deploy/README.md) · [Anti-Patterns](08-local-ai-ve-production-deploy/anti-patterns.md) |

---

## Uçtan Uca Projeler

Her modülden edinilen pratikleri birleştiren, çalıştırılabilir mini sistemler:

1. **[01 · Araç Destekli Araştırma Ajanı](projeler/01-arac-destekli-arastirma-ajani/README.md):** Çoklu kaynak arama, kaynak doğrulama, çelişki kontrolü ve kaynakçalı rapor üretimi.
2. **[02 · Test ve Diff Üreten Kodlama Ajanı](projeler/02-test-ve-diff-ureten-kodlama-ajani/README.md):** Hedef kodu inceleyen, birim testi çalıştıran, unified diff yaması üreten ve izole alanda kendini doğrulayan kodlama harness'ı.
3. **[03 · Hibrit Multi-Agent Otomasyon Sistemi](projeler/03-hibrit-multi-agent-otomasyon-sistemi/README.md):** Yerel yönlendirici (router), paralel uzman işçiler, güvenlik/kalite denetçisi (critic) ve trace çıktısı üreten tam hibrit boru hattı.

---

## Her Modülün Standart İçeriği

Repodaki her modül tutarlı bir öğrenme akışı izler:

1. **Kavram ve Mimari Kararlar (`README.md`):** Bileşenlerin ne işe yaradığı, hangi senaryoda hangi tasarımın seçileceği, maliyet/gecikme dengesi ve mimari diyagramlar.
2. **Çalışan Kod Örnekleri (`examples/`):** Kavramı doğrudan gösteren sade, sıfır ağır bağımlılıklı ve çalıştırılabilir Python örnekleri.
3. **Yaygın Hatalar (`anti-patterns.md`):** Sahada en sık yapılan tasarım yanlışları, gerçek patlama senaryoları ve bunların nasıl önleneceği.

---

## Hızlı Başlangıç ve Kurulum

### 1. Repoyu Klonla ve Ortamı Hazırla

```bash
git clone https://github.com/bahattinyunus/yapay-zeka-ajan-muhendisligi.git
cd yapay-zeka-ajan-muhendisligi
cp .env.example .env
```

> **Not:** Örneklerin tamamı Python 3.10+ standart kütüphanesi ile çalışacak şekilde tasarlanmıştır. İsteğe bağlı ek araçlar için `pip install -r requirements.txt` komutunu çalıştırabilirsiniz.

### 2. Çalışma Modunu Seç

* **Çevrimdışı / Mock Mod (Varsayılan):** `LLM_PROVIDER=mock` — API anahtarı olmadan tüm örnekleri ve projeleri deterministik olarak çalıştırıp mimari akışı gözlemleyebilirsiniz.
* **Bulut API Modu:** `.env` dosyasında `LLM_PROVIDER=openai` ve `OPENAI_API_KEY=...` tanımlayın (OpenAI veya OpenAI uyumlu herhangi bir endpoint desteklenir).
* **Yerel (Local) Model Modu:** `.env` dosyasında `LLM_PROVIDER=ollama`, `OLLAMA_BASE_URL=http://localhost:11434` ve `LOCAL_MODEL=qwen2.5:7b` tanımlayın.

### 3. Örnekleri ve Testleri Çalıştır

```bash
# Örnek bir modülü çalıştır
python 04-tek-ajan-ve-arac-kullanimi/examples/01_react_ajani.py

# Uçtan uca bir projeyi çalıştır
python projeler/03-hibrit-multi-agent-otomasyon-sistemi/main.py

# Tüm modül örneklerini ve projeleri doğrulayan test paketini çalıştır
python -m unittest discover -s tests -v
```

---

## Nasıl Çalışılır ve Katkı Verilir?

1. Modülleri **01'den 08'e** sırayla incele; her modüldeki örnekleri önce `mock` modda, ardından kendi yerel (Ollama) ve bulut (API) modellerinle çalıştırıp gecikme/kalite farklarını karşılaştır.
2. `anti-patterns.md` dosyalarını kendi üretim sistemlerinle kıyaslayarak kontrol listesi (checklist) olarak kullan.
3. Yeni bir desen, karşılaştırma notu, örnek uygulama veya anti-pattern eklemek istersen ilgili modül dizini altında issue açabilir veya pull request gönderebilirsin.

---

## Lisans

Bu repo eğitim ve açık kaynak paylaşım amacıyla hazırlanmıştır; lisans detayları [LICENSE](LICENSE) dosyasında belirtilir.

---

<!-- ARAT-DYNAMICS-BRAND -->
<div align="center">

<h3>yapay zeka ajan muhendisligi — YAPAY ZEKA</h3>

<p>
  <i>Akıllı sistemler, veri ve geleceğin teknolojileri için geliştirilen öncü çalışma.</i>
</p>

<p>
  <a href="https://github.com/ARAT-DYNAMICS">
    <img src="https://img.shields.io/badge/ARAT_DYNAMICS-ENGINEERING-0B1F3A?style=for-the-badge" alt="Arat Dynamics Engineering" />
  </a>
  <a href="https://github.com/bahattinyunus/yapay-zeka-ajan-muhendisligi#readme">
    <img src="https://img.shields.io/badge/PROJECT%20FOCUS-YAPAY%20ZEKA-C8102E?style=for-the-badge" alt="PROJECT FOCUS: YAPAY ZEKA" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/OPEN_SOURCE-ARAT_DYNAMICS-1E293B?style=for-the-badge" alt="Open source by Arat Dynamics" />
  </a>
</p>

<p>
  <strong>Building What Comes Next</strong><br/>
  <sub>Tasarım &amp; Mühendislik: <a href="https://github.com/ARAT-DYNAMICS"><strong>Arat Dynamics</strong></a> &nbsp;·&nbsp; <a href="https://github.com/bahattinyunus"><strong>Bahattin Yunus ÇETİN</strong></a></sub>
</p>

<p>
  <sub><a href="https://github.com/bahattinyunus/yapay-zeka-ajan-muhendisligi#readme">↑ Başa Dön</a></sub>
</p>

</div>
<!-- /ARAT-DYNAMICS-BRAND -->
