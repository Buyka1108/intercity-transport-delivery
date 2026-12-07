# Лаборатори 16 — Бие даалт 2 хамгаалалт

## Зорилго
Intercity сургалтын төслийн шаардлага, хөгжүүлэлтийн процесс, автомат тест, CI, локал deployment, monitoring болон retrospective-ийг танилцуулах.

## Баг
Ж.Булган — Product Owner; Ж.Буянхишиг — Scrum Master; Э.Бүрэнбаяр — Development Team. Бүх гишүүн хөгжүүлэлтэд оролцоно.

## Баталгаажсан үр дүн (2026.12.07)
- main: 502655e, Lab 14 merge; lab16-final-demo салбар үүссэн.
- Python 3.14.5: 42 тестийн гүйцэтгэл OK (0.006 секунд). 19 AI тестийг AI болон review хийсэн хэрэгжүүлэлтэд тус бүр ажиллуулж, 4 нэмэлт regression тест ажиллуулсан.
- Docker Compose: app, Redis, Prometheus, Grafana дөрвүүл Up; Redis healthy.
- Веб демо: жишээ аялал, сул суудал, төлөв, Redis visits. Бүрэн захиалга/төлбөрийн production систем биш.
- Prometheus: intercity target UP (шинэ screenshot).
- Lab 13 өмнөх alert FIRING нотолгоо байгаа. 03_grafana_dashboard.png нь график биш, Save dashboard цонх тул шинэ график авах шаардлагатай.
- DORA: зохиомол 15 deployment, 30 хоног; DF 3.50/week, LT 8h, CFR 13.33%, TTR 3h.

## CI
Одоогийн .github/workflows/ci.yml: push/pull_request, Python 3.12, pytest lab6/tests lab10/tests, Pylint, Node 24, npm audit. Lab12 CI-д хараахан ороогүй. Автомат deployment байхгүй. Шинэ CI run баталгаажуулах шаардлагатай.

## Материал
- [Demo plan](DEMO_PLAN.md)
- [Ярих текст](SPEAKER_SCRIPT.md)
- [Асуулт хариулт](QA.md)
- [PPT](PRESENTATION.pptx)
- [Тест](evidence/test-results.txt), [Docker](evidence/docker-status.txt), [DORA](evidence/dora-results.txt)

Lab 15 тусдаа материал архивт байхгүй. Peer evaluation болон багшийн feedback хамгаалалтын үеэр хийгдэнэ.
