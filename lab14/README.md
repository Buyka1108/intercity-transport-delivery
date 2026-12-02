# Лаборатори 14 — DORA Metrics тооцоолол, Sprint Retrospective

**Хичээл:** F.CS316 — Программ хангамж хөгжүүлэлтийн процесс

**Төсөл:** Intercity Transport & Delivery

**Баг:** 15

**Огноо:** 2026.12.02

**Холбоотой CLO:** CLO2, CLO6

---

## 1. Багийн бүрэлдэхүүн

| № | Оюутны нэр | Оюутны код | Багийн үүрэг |
|---|---|---|---|
| 1 | Ж.Булган | B232270062 | Product Owner, Developer |
| 2 | Ж.Буянхишиг | B232270114 | Scrum Master, Developer |
| 3 | Э.Бүрэнбаяр | B242270084 | Developer |

### 1.1. Лаборатори 14-ийн ажлын хуваарилалт

| Гишүүн | Хариуцах ажил |
|---|---|
| Ж.Булган | Deployment өгөгдөл бэлтгэх, Excel тооцоолол, DORA онол, үндсэн тайлан |
| Ж.Буянхишиг | Python тооцоолол, хэмжүүрийн ангилал, Sprint Retrospective |
| Э.Бүрэнбаяр | Үр дүнгийн баталгаажуулалт, нотлох баримт, Action Items |
| Бүх гишүүн | Үр дүн хэлэлцэх, сайжруулалтын төлөвлөгөөг баталгаажуулах |

Энэхүү хүснэгт нь лабораторийн ажлын хариуцлагын хуваарилалт юм.

## 2. Лабораторийн зорилго

1. DORA-ийн дөрвөн үндсэн үзүүлэлтийг судлах.
2. Deployment өгөгдлөөс хэмжүүрүүдийг тооцоолох.
3. Үр дүнг Elite, High, Medium, Low ангилалтай харьцуулах.
4. Лаборатори 1–13-ын ажлыг эргэн дүгнэх.
5. Хэмжигдэхүйц сайжруулалтын төлөвлөгөө боловсруулах.

## 3. Ашигласан технологи

| Хэрэгсэл | Зориулалт |
|---|---|
| Microsoft Excel | Өгөгдөл хадгалах, томьёогоор тооцоолох |
| Python 3 | Тооцооллыг давхар баталгаажуулах |
| CSV | Deployment өгөгдлийг бүтэцтэй хадгалах |
| Git | Хувилбарын удирдлага |
| GitHub | Тайлан болон нотлох баримт хадгалах |
| VS Code | Код болон баримт бичиг боловсруулах |
| Ubuntu WSL2 | Команд ажиллуулах орчин |

## 4. Төслийн танилцуулга

Intercity Transport & Delivery нь хот хооронд болон хот дотор зорчигч машинд дайгдах, жолооч аялал үүсгэх, бараа эд зүйл дайх болон хүргэлтийн үйлчилгээг зохион байгуулах зориулалттай төсөл юм.

Өмнөх лабораториудад тус төслийг жишээ болгон Agile төлөвлөлт, Git workflow, автомат тест, CI, Docker, Kubernetes, кодын чанар болон мониторингийн аргуудыг судалсан.

Энэ лабораторид хөгжүүлэлтийн процессын хурд, тогтвортой байдлыг DORA Metrics ашиглан үнэлнэ.

## 5. DORA Metrics-ийн онол

DORA буюу DevOps Research and Assessment нь программ хангамжийн хүргэлтийн гүйцэтгэлийг хэмжих аргачлал юм.

Энэ лабораторид уламжлалт дөрвөн үндсэн хэмжүүрийг ашигласан.

### 5.1. Deployment Frequency (DF)

Тодорхой хугацаанд хэдэн удаа deployment хийснийг хэмжинэ.

Томьёо:

DF = Нийт deployment / Ажиглалтын хоног × 7

Нэгж: deployment/week

### 5.2. Lead Time for Changes (LT)

Кодын өөрчлөлт commit хийгдсэнээс deployment хийгдэх хүртэлх хугацааг хэмжинэ.

Томьёо:

Lead Time = Deployment time - Commit time

Average Lead Time = Нийт lead time / Deployment-ийн тоо

Нэгж: цаг

### 5.3. Change Failure Rate (CFR)

Нийт deployment-ийн хэдэн хувь нь алдаа гаргаж, засвар эсвэл rollback шаардаж байгааг хэмжинэ.

Томьёо:

CFR = Амжилтгүй deployment / Нийт deployment × 100%

Нэгж: хувь

### 5.4. Time to Restore (TTR)

Deployment-ээс үүдэлтэй алдаа гарснаас системийг сэргээх хүртэлх дундаж хугацааг хэмжинэ.

Томьёо:

Restore Time = Restore time - Failure time

Average TTR = Нийт сэргээх хугацаа / Алдааны тоо

Нэгж: цаг

## 6. Өгөгдөл цуглуулах

Төслийн Git түүхийг evidence/git-history.txt файлд хадгалсан.

Git түүх нь commit болон pull request-ийн бодит мэдээллийг агуулна. Гэхдээ Git commit нь production deployment хийгдсэнийг дангаараа батлахгүй.

Бодит deployment болон incident бүртгэл хангалтгүй тул багшийн зөвшөөрсөн жишиг өгөгдлийн хувилбарыг ашигласан.

### 6.1. Өгөгдлийн ерөнхий мэдээлэл

| Үзүүлэлт | Утга |
|---|---|
| Өгөгдлийн төрөл | Synthetic training data |
| Эхлэх огноо | 2026.11.01 |
| Дуусах огноо | 2026.11.30 |
| Ажиглалтын хугацаа | 30 хоног |
| Нийт deployment | 15 |
| Амжилттай deployment | 13 |
| Амжилтгүй deployment | 2 |

### 6.2. Deployment өгөгдлийн бүтэц

| Талбар | Тайлбар |
|---|---|
| id | Deployment дугаар |
| commit_time | Commit хийсэн хугацаа |
| deploy_time | Deployment хийсэн хугацаа |
| status | Success эсвэл Failed |
| failure_time | Алдаа гарсан хугацаа |
| restore_time | Систем сэргэсэн хугацаа |
| lead_time_hours | Өөрчлөлт хүргэх хугацаа |
| restore_hours | Сэргээх хугацаа |

Бүрэн өгөгдөл: [deployment-data.csv](deployment-data.csv)

## 7. DORA Metrics-ийн тооцоолол

### 7.1. Deployment Frequency

DF = 15 / 30 × 7

DF = 3.50 deployment/week

### 7.2. Lead Time for Changes

Нийт lead time = 120 цаг

LT = 120 / 15

LT = 8.00 цаг

### 7.3. Change Failure Rate

CFR = 2 / 15 × 100

CFR = 13.33%

Амжилттай deployment-ийн хувь = 86.67%

### 7.4. Time to Restore

D-05 deployment: 2 цаг

D-11 deployment: 4 цаг

TTR = (2 + 4) / 2

TTR = 3.00 цаг

## 8. Гүйцэтгэлийн ангилал

Дараах босгыг сургалтын зориулалтаар сонгосон. Энэ нь DORA-ийн тодорхой жилийн албан ёсны benchmark хүснэгт биш.

| Metric | Elite | High | Medium | Low |
|---|---|---|---|---|
| DF | 7+/week | 1–7/week | 1/month–1/week | <1/month |
| LT | <1 hour | 1–24 hours | 1–7 days | >7 days |
| CFR | 0–5% | >5–15% | >15–30% | >30% |
| TTR | <1 hour | 1–24 hours | 1–7 days | >7 days |

### 8.1. Тооцооллын нэгдсэн үр дүн

| Metric | Үр дүн | Ангилал |
|---|---:|---|
| Deployment Frequency | 3.50/week | High |
| Lead Time for Changes | 8.00 hours | High |
| Change Failure Rate | 13.33% | High |
| Time to Restore | 3.00 hours | High |

Жишиг өгөгдлийн дөрвөн үзүүлэлт High ангилалд багтаж байна.

Энэ ангилал нь багийн бодит production гүйцэтгэлийг баталгаажуулсан үнэлгээ биш бөгөөд сургалтын өгөгдөлд хийсэн тооцооллын үр дүн юм.

## 9. Excel тооцоолол

Lab14_DORA_Metrics.xlsx файл нь хоёр worksheet-ээс бүрдэнэ.

- Deployments: 15 deployment-ийн өгөгдөл.
- DORA Summary: Дөрвөн хэмжүүрийн нэгдсэн тооцоолол.

Excel файл: [Lab14_DORA_Metrics.xlsx](Lab14_DORA_Metrics.xlsx)

## 10. Python баталгаажуулалт

Excel-ийн тооцооллыг Python ашиглан давхар шалгах боломжтой.

Ажиллуулах команд:

    cd lab14
    python3 calculate_dora.py

Үр дүнг файлд хадгалах:

    python3 calculate_dora.py | tee evidence/dora-results.txt

Хүлээгдэж буй үр дүн:

    Total deployments: 15
    Successful deployments: 13
    Failed deployments: 2
    Deployment Frequency: 3.50 deploys/week
    Lead Time for Changes: 8.00 hours
    Change Failure Rate: 13.33%
    Time to Restore: 3.00 hours

Бодит ажиллуулалтын гаралт:
[evidence/dora-results.txt](evidence/dora-results.txt)

## 11. Sprint Retrospective

### 11.1. Юу сайн болсон бэ?

- Agile төлөвлөлт болон багийн ажлын зохион байгуулалт.
- Git branch, pull request, code review ашигласан.
- Автомат тест болон CI шалгалт хэрэгжүүлсэн.
- Docker Compose, Kubernetes туршсан.
- AI code review болон статик шинжилгээ хийсэн.
- Prometheus, Grafana мониторинг болон alert туршсан.

### 11.2. Юуг сайжруулах шаардлагатай вэ?

- Бодит deployment бүртгэл бий болгох.
- Алдаа сэргээх хугацааг тогтмол хэмжих.
- CI/CD процессыг сайжруулах.
- Багийн code review болон баримтжуулалтыг стандартчилах.

### 11.3. Дараагийн удаа юуг өөрөөр хийх вэ?

- Хариуцагч, хугацаа, шалгууртай action item тодорхойлох.
- Deployment өгөгдлийг тогтмол бүртгэх.
- Sprint бүрийн дараа DORA Metrics тооцоолох.
- Бодит хэмжүүрт үндэслэн сайжруулалт хийх.

Дэлгэрэнгүй: [retrospective.md](retrospective.md)

## 12. Action Items

| ID | Сайжруулалт | Хариуцагч |
|---|---|---|
| AI-01 | Deployment бүртгэл | Ж.Булган |
| AI-02 | CI болон code review | Ж.Буянхишиг |
| AI-03 | Rollback болон recovery | Э.Бүрэнбаяр |
| AI-04 | Monitoring стандартчилал | Ж.Буянхишиг, Э.Бүрэнбаяр |
| AI-05 | DORA болон Retrospective | Бүх гишүүн |

Дэлгэрэнгүй: [action-items.md](action-items.md)

## 13. Файлын бүтэц

    lab14/
    ├── README.md
    ├── Lab14_DORA_Metrics.xlsx
    ├── deployment-data.csv
    ├── calculate_dora.py
    ├── retrospective.md
    ├── action-items.md
    └── evidence/
        ├── git-history.txt
        └── dora-results.txt

## 14. Нотлох баримт

| Файл | Зориулалт |
|---|---|
| evidence/git-history.txt | Төслийн Git түүх |
| evidence/dora-results.txt | Python тооцооллын үр дүн |
| Lab14_DORA_Metrics.xlsx | Excel тооцооллын хүснэгт |
| deployment-data.csv | 15 deployment-ийн жишиг өгөгдөл |
| retrospective.md | Sprint Retrospective |
| action-items.md | Сайжруулалтын төлөвлөгөө |

## 15. Дүгнэлт

Энэхүү лабораторийн хүрээнд DORA Metrics-ийн дөрвөн үндсэн үзүүлэлтийг 15 жишиг deployment өгөгдөл ашиглан тооцоолсон.

Deployment Frequency 3.50 удаа/долоо хоног, Lead Time 8 цаг, Change Failure Rate 13.33 хувь, Time to Restore 3 цаг гэсэн үр дүн гарсан.

Мөн лаборатори 1–13-ын ажлыг эргэн дүгнэж, хөгжүүлэлтийн процессын давуу тал, сайжруулах шаардлагатай асуудлуудыг тодорхойлсон. Багийн гишүүдийн үндсэн үүрэгт нийцүүлэн таван сайжруулалтын ажил төлөвлөсөн.

Цаашид бодит deployment өгөгдлийг тогтмол цуглуулж, DORA Metrics-ийг хэмжин, программ хангамжийн хөгжүүлэлтийн хурд, чанар, найдвартай байдлыг сайжруулах боломжтой.

## 16. Ашигласан эх сурвалж

- DORA: https://dora.dev/
- DORA Metrics: https://dora.dev/guides/dora-metrics-four-keys/
- GitHub Actions: https://docs.github.com/en/actions
- Prometheus: https://prometheus.io/docs/
- Grafana: https://grafana.com/docs/
- Intercity төслийн лаборатори 1–13-ын материал.
- Багшийн лаборатори 14-ийн удирдамж.

