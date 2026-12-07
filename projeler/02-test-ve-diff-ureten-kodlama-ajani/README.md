# Proje 02 · Test ve Diff Üreten Kodlama Ajanı

Bu proje; **Modül 06 (Coding Agents & Agentic Harness)** ve **Modül 07 (Deterministik Doğrulama)** kavramlarını uçtan uca birleştirir.

## Ne Yapar?

1. İzole bir geçici çalışma alanı (sandbox) oluşturur.
2. Hedef Python dosyasını analiz eder ve uç durumları kapsayan `unittest` paketi üretir.
3. Mevcut kodu test ederek hatayı yakalar (red phase).
4. Minimal yama uygular, testleri tekrar çalıştırır (green phase) ve incelemeye hazır **unified diff** üretir.

## Çalıştırma

```bash
python projeler/02-test-ve-diff-ureten-kodlama-ajani/main.py
```
