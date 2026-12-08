# CS316 — Нэгдсэн Intercity MVP: лаборатори → бодит бүтээгдэхүүн

## 1. Хүлээн авах шалгуур
- US-01: бүртгэл, login, session; US-02/03: хот/хот хооронд маршрут, суудал/даац шүүх.
- US-04: жолоочийн машин, улсын дугаар, үнэлгээ; US-05: хүн дайгдах хүсэлт; US-07: цуцлалт, багтаамж буцаах.
- US-08: дууссан аялалд үнэлгээ; US-09/10: аялал үүсгэх, цаг/сул суудал/даац, засах.
- US-11: жолооч зөвшөөрөх/татгалзах; US-12: бараа дайх, тайлбар, хүлээн авагч; US-13: илгээгч төлөв харах.
- US-14/15: хүлээн авагч нууц холбоосоор хянаж, кодоор баталгаажуулах (мөн жолооч код оруулж болно).
- US-06 (төлбөр) болон US-10-ын үнэ: **хамрах хүрээнээс хассан**. Анхны backlog-ийн түүхийг устгаагүй.

## 2. Лабораторийн бодит холбоос

| Лаб | Нэгдсэн ажлын үр дүн | Нотолгоо / төлөв |
|---|---|---|
| 2 | Дээрх US → функционал | API тест + UI smoke бэлэн |
| 3 | Sprint 1-ийн 7 story, дараагийн хүргэлт/үнэлгээний ажлууд | кодын traceability; SP нь цаг биш |
| 4 | Kanban, WIP, Review | доорх бодит ажлын самбар; гишүүд өөрсдөө шилжилтийн хугацаа тэмдэглэнэ |
| 6 | Git branch/merge + бодит API дотор lab6.booking.booking_allowed | test_passenger_uses_lab6_gate; жинхэнэ PR review багийн гишүүд хийнэ |
| 7 | .github/workflows/intercity-app.yml | шинэ GitHub Actions run шаардлагатай |
| 8 | Dockerfile root context, Compose, persistent data | CI image build, health, browser, logs; локал Docker ажиллуулж баталгаажуулна |
| 9 | 3 stateless web gateway + 1 SQLite API, PVC, Service, health probe | K8S.cmd, before/after нотолгоо; Minikube дээр ажиллуулах үлдсэн |
| 10 | өмнөх 24 policy test + API integration/regression | нэг CI workflow-д хамруулсан |
| 11 | Pylint E/F quality gate, JS syntax, өмнөх бүрэн Pylint gate хэвээр | CI run шаардлагатай; хуучин 10/10-ийг шинэ кодын дүн гэж хэлэхгүй |
| 12 | lab12.booking.request_allowed шууд импорт, route, OPEN, жин, bool reject | 42 хуучин тест болон API тест ажилласан; транзакцад дахин шалгаж нөөцөлнө |
| 13 | бодит API /metrics, Prometheus, Grafana, HighRequestRate | tools/monitoring_load.py + dashboard; Docker runtime үр дүн авах үлдсэн |
| 14 | бодит commit → Compose deployment attempt бүртгэл | tools/deploy.py; хэмжээгүй үед N/A, хуучин synthetic өгөгдлийг бодит гэж тооцохгүй |
| 16 | нэг веб дээр бүх demo, QA, evidence | API ажилласан; browser/Docker/K8s/CI-г орчинд ажиллуулна |

Lab 5, 15-ын тусгай даалгаврын материал одоогийн репод байхгүй. Хийсэн гэж тэмдэглээгүй.

## 3. Архитектур
```mermaid
flowchart TD
  P[Browser: зорчигч, жолооч, илгээгч, хүлээн авагч] --> W[Web gateway x3: Kubernetes]
  W --> A[Python API x1]
  A --> B[lab6 + lab12 policy]
  A --> DB[(SQLite PVC)]
  A --> M[Prometheus: Compose]
  M --> G[Grafana]
```
Локал Python/Compose орчинд браузер API-д шууд холбогдоно. Kubernetes дахь SQLite нь нэг writer API; 3 gateway нь ижил өгөгдлийн сан руу дамжуулдаг. Энэ нь 3 API replica эсвэл production high availability гэсэн үг биш.

### ERD (өгөгдлийн сангийн жинхэнэ хүснэгтүүд)
```mermaid
erDiagram
  USERS ||--o{ SESSIONS : owns
  USERS ||--o{ TRIPS : creates
  USERS ||--o{ REQUESTS : submits
  TRIPS ||--o{ REQUESTS : includes
  USERS ||--o{ NOTIFICATIONS : receives
  USERS ||--o{ RECURRING : saves
```

### Хүсэлт ба нөөцлөлтийн sequence
```mermaid
sequenceDiagram
  participant U as Зорчигч
  participant A as API
  participant D as SQLite
  participant J as Жолооч
  U->>A: POST /api/requests
  A->>D: BEGIN IMMEDIATE
  A->>D: OPEN, route, capacity шалгах
  A->>D: PENDING хүсэлт + суудал хасах
  D-->>A: COMMIT
  A-->>U: Хүсэлтийн ID
  J->>A: accept / reject
  A->>D: Төлөв шинэчлэх, reject бол нөөц буцаах
  D-->>A: COMMIT
  A-->>J: Амжилттай
```

## 4. Багийн бодит ажлын самбар / PR
| Гишүүн | Дараагийн баталгаажуулах ажил | Review хийх хүн |
|---|---|---|
| Ж.Булган | UI acceptance, passenger/cargo/recipient browser demo, screenshot | Ж.Буянхишиг |
| Ж.Буянхишиг | CI, Docker, Minikube, monitoring, бодит deployment log | Э.Бүрэнбаяр |
| Э.Бүрэнбаяр | API, schema, transaction, recipient token болон regression | Ж.Булган |

Төлөв: код бэлтгэгдсэн → багийн гишүүдийн бодит review хүлээгдэж буй. Нэг хүн 36, нийт 108 хүн-цаг нь өмнөх **төлөвлөгөө**, таймшит биш. 2,093,000₮ нь нөхцөлт төсөв. PR-ийг бодитоор хүмүүс өөрсдийн бүртгэлээр үүсгэн review хийж, бодит хугацаа/commit-оо бүртгэнэ; хийсэн мэт зохиомол commit эсвэл review гаргахгүй.

## 5. Баталгаажуулах командууд (репогийн үндсэн хавтсаас)

```bat
python -B -m unittest discover -s intercity-app/tests -v
cd intercity-app
python -B server.py --demo
```
Веб: http://localhost:8080. Docker ашиглах бол дээрх Python серверийг Ctrl+C-р зогсооно.

```bat
cd /d C:\Users\zolbi\intercity-transport-delivery\intercity-app
set SEED_DEMO=1
docker compose --profile monitoring up -d --build
docker compose ps
python tools\monitoring_load.py
```
Prometheus: http://localhost:9091/targets; Grafana: http://localhost:3002; app: http://localhost:8080.
Grafana dashboard дээр Intercity-ийг сонгоно. Default demo Grafana нэвтрэх admin/admin (анх нэвтрэхдээ солих). Alert нь бодит ачааллаар FIRING болохыг шалгана. Kubernetes: `K8S.cmd`, 8081 порт. Энэ нь тусдаа PVC-тай demo орчин.

DORA: шинэ кодоо Git-д commit хийсний дараа, 8080 дээр Python сервер ажиллаагүй үед:
```bat
python tools\deploy.py deploy
python tools\deploy.py report
```
Deployment бүрийн бодит үр дүнг deployment-events.jsonl-д хадгална. 30 хоногийн локал Compose proxy metrics; production DORA-тай ижил гэж үзэхгүй.

Browser test: шинээр эхлүүлсэн demo DB ашиглах (давтан ажиллуулбал өмнөх ижил маршрутууд байж болно).
```bat
cd /d C:\Users\zolbi\intercity-transport-delivery
python -m pip install playwright
python -m playwright install chromium
python intercity-app\browser-tests\smoke.py
```
CI нь browser screenshots ба container logs-ийг artifact-д хадгална.

## 6. Хязгаарлалт
Нийтийн орчинд гаргахын өмнө TLS, SMS/identity verification, real-time GPS, PostgreSQL, rate limiting болон security review хэрэгтэй. Нууц tracking холбоосыг зөвхөн хүлээн авагчтай хуваалцана. Энэ нь локал MVP; төлбөр огт байхгүй.
