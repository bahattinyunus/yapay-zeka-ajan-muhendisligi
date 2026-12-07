# 06 · Coding Agents ve Agentic Workflows

Kodlama ajanları (Coding Agents), yalnızca kod parçacığı üreten tamamlama (autocomplete) araçları değil; **kod tabanını okuyan, plan yapan, yama (diff/patch) uygulayan, test/linter çalıştıran ve hata çıktısına göre kendini düzelten** kapalı döngü mühendislik sistemleridir.

---

## 1. Agentic Harness Mimarisi

Bir kodlama ajanının başarısı %50 model kalitesine, **%50 etrafındaki harness (koşum/çevre) tasarımına** bağlıdır:

1. **Repo Keşfi (Navigation):** Tüm dosyaları okumak yerine dizin ağacı, sembol/grep araması ve yalnızca ilgili satır aralıklarını okuma.
2. **İzole Çalışma Alanı (Sandbox / Worktree):** Ajan değişiklikleri ana çalışma dizini yerine izole container veya geçici `git worktree` / sandbox içinde yapar.
3. **Minimal Diff Üretimi:** Dosyanın tamamını baştan yazmak yerine hedefli unified diff / patch uygulamak hem hatayı hem token tüketimini azaltır.
4. **Deterministik Doğrulama Döngüsü:** `pytest` / `unittest` / `ruff` / `mypy` çıktıları doğrudan geri bildirim olarak ajana verilir (Self-Healing Loop).
5. **İnsan Onaylı Git/PR Akışı:** Ajan dal (branch) ve diff üretir; canlıya alma / merge kararı mühendistedir.

```mermaid
flowchart LR
    T["Görev / Bug Raporu"] --> N["Kod Tabanı Keşfi"]
    N --> P["Minimal Diff / Patch"]
    P --> S["Sandbox Test Çalıştırma"]
    S -->|Test Kaldı & Tur < Max| F["Hata Çıktısını Analiz Et"]
    F --> P
    S -->|Testler Geçti| PR["Diff + Test Raporu\n(İnsan İncelemesine Hazır)"]
```

---

## Çalışan Örnekler

* [`examples/01_mini_coding_agent_harness.py`](examples/01_mini_coding_agent_harness.py): İzole geçici çalışma alanında (sandbox) hatalı bir modülü tespit eden, unified diff üreten, `unittest` çalıştıran ve test geçene kadar kendini düzelten mini coding agent harness'ı.

## Yaygın Hatalar

Bu modüldeki saha hataları için [`anti-patterns.md`](anti-patterns.md) dosyasına bakın.
