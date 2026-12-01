# Лаборатори 13 — Prometheus, Grafana ашиглан хяналтын самбар байгуулах

**Хичээл:** CS316 — Программ хангамж хөгжүүлэлтийн процесс  
**Багш:** Алимаа  
**Багийн дугаар:** 15  
**Төсөл:** Intercity — Хот хоорондын тээвэр ба хүргэлтийн систем  
**Холбогдох CLO:** CLO4  
**Гүйцэтгэсэн огноо:** 2026.12.01

---

## 1. Багийн бүрэлдэхүүн

| № | Оюутны нэр | Оюутны код | Багийн үүрэг |
|---|---|---|---|
| 1 | Ж.Булган | B232270062 | Product Owner, Development Team |
| 2 | Ж.Буянхишиг | B232270114 | Scrum Master, Development Team |
| 3 | Э.Бүрэнбаяр | B242270084 | Development Team |

**GitHub repository:** https://github.com/Buyka1108/intercity-transport-delivery

**Ажилласан branch:** `lab13-monitoring`

## 2. Лабораторийн зорилго

Энэхүү лабораторийн ажлын зорилго нь Prometheus болон Grafana ашиглан программ хангамжийн ажиллагааг хянах, системийн хэмжилтийн өгөгдлийг цуглуулах, бодит хугацаанд дүрслэн харуулах, хэвийн бус ачаалал үүсэх үед анхааруулга өгөх механизмыг хэрэгжүүлэхэд оршино.

Лабораторийн хүрээнд дараах зорилтуудыг хэрэгжүүлсэн.

- Prometheus болон Grafana-г Docker Compose ашиглан локал орчинд ажиллуулах.
- Лаборатори 8-ын Intercity аппликейшнд `/metrics` endpoint нэмэх.
- HTTP хүсэлтийн тоо болон хариу өгөх хугацааг хэмжих.
- Prometheus ашиглан хэмжилтийн өгөгдөл цуглуулах.
- Grafana ашиглан гурван panel бүхий хяналтын самбар байгуулах.
- Хиймэл ачаалал үүсгэж системийн үзүүлэлтүүдийн өөрчлөлтийг ажиглах.
- Тогтоосон босгоос хэтрэхэд alert идэвхжих нөхцөлийг шалгах.

## 3. Төслийн танилцуулга

Intercity нь хот хоорондын болон хот доторх зорчигч тээвэр, машинд дайгдах, бараа эд зүйл дайх, хүргэлтийн үйлчилгээг нэгтгэсэн систем юм.

Системийн хэвийн ажиллагааг хангахын тулд серверийн ачаалал, хэрэглэгчийн хүсэлтийн тоо, хариу үйлдлийн хугацааг тогтмол хянах шаардлагатай.

Энэ лабораторид өмнөх лаборатори 8-д ашигласан Node.js аппликейшнийг суурь болгон авч, monitoring буюу хяналтын боломжийг нэмсэн.

Үндсэн бизнес логикийг өөрчлөхөөс илүүтэйгээр аппликейшний ажиллагааны хэмжилтийг цуглуулах, боловсруулах, дүрслэхэд анхаарсан.

## 4. Ашигласан технологи

| Технологи | Хувилбар | Зориулалт |
|---|---|---|
| Node.js | 22 Alpine | Аппликейшний сервер |
| Docker | 29.5.3 | Контейнер ажиллуулах |
| Docker Compose | 5.1.4 | Олон сервисийг удирдах |
| Prometheus | 3.5.0 | Metrics цуглуулах, alert үнэлэх |
| Grafana | 12.1.0 | Хяналтын самбар байгуулах |
| Redis | 7 Alpine | Хандалтын тоо хадгалах |
| Ubuntu WSL2 | Linux орчин | Команд ажиллуулах |
| Visual Studio Code | IDE | Код болон тохиргоо боловсруулах |
| Git, GitHub | Version control | Хувилбарын удирдлага |

## 5. Системийн архитектур

Лабораторийн monitoring архитектур нь Application, Redis, Prometheus, Grafana гэсэн дөрвөн үндсэн сервисээс бүрдэнэ.

```mermaid
flowchart LR
    U[Хэрэглэгч] -->|HTTP Request| A[Intercity Application]
    A -->|Хандалтын тоо| R[(Redis)]
    P[Prometheus] -->|Scrape /metrics| A
    P -->|Alert rule evaluation| AL[HighRequestRate Alert]
    G[Grafana] -->|PromQL Query| P
    G --> D[Monitoring Dashboard]
```

### 5.1. Сервисүүдийн үүрэг

| Сервис | Хаяг | Үүрэг |
|---|---|---|
| Application | http://localhost:3013 | HTTP хүсэлт боловсруулах |
| Redis | redis:6379 | Хандалтын тоо хадгалах |
| Prometheus | http://localhost:9090 | Metrics цуглуулах, alert шалгах |
| Grafana | http://localhost:3001 | Metrics дүрслэх |

Prometheus нь Docker-ийн дотоод сүлжээгээр `app:3000/metrics` хаягаас өгөгдөл цуглуулна.

Grafana нь `http://prometheus:9090` хаягаар Prometheus-тэй холбогдож, PromQL асуулгаар хэмжилтийн өгөгдлийг авна.

## 6. Төслийн файлын бүтэц

```text
lab13/
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── package.json
├── package-lock.json
├── server.js
├── prometheus.yml
├── alert-rules.yml
├── README.md
├── public/
│   └── index.html
├── grafana/
│   └── dashboard.json
└── evidence/
    ├── compose-status.txt
    ├── 02_prometheus_target.png
    ├── 03_grafana_datasource.png
    ├── 03_grafana_dashboard.png
    ├── 04_alert_inactive.png
    └── 05_alert_firing.png
```

| Файл | Зориулалт |
|---|---|
| server.js | Аппликейшний логик болон metrics |
| Dockerfile | Аппликейшний Docker image үүсгэх |
| docker-compose.yml | Дөрвөн сервисийн тохиргоо |
| prometheus.yml | Prometheus scrape тохиргоо |
| alert-rules.yml | Alert дүрмийн тохиргоо |
| dashboard.json | Grafana dashboard-ийн экспорт |
| evidence/ | Туршилтын үр дүн, нотлох баримт |

## 7. Лабораторийн ажлын гүйцэтгэл

### 7.1. Алхам 1 — Docker Compose бэлтгэх

Лаборатори 8-ын аппликейшнийг ашиглан Docker Compose тохиргоонд Prometheus болон Grafana сервисүүдийг нэмсэн.

Docker болон Docker Compose-ийн хувилбарыг шалгасан.

```bash
docker --version
docker compose version
docker info
```

Docker Desktop болон WSL2 орчин хэвийн ажиллаж байгааг баталгаажуулсан.

Docker Compose тохиргоонд дараах сервисүүдийг тодорхойлсон.

- app
- redis
- prometheus
- grafana

Мөн Redis, Prometheus, Grafana-ийн өгөгдлийг хадгалах Docker volume ашигласан.

### 7.2. Алхам 2 — Metrics endpoint нэмэх

Intercity аппликейшний `server.js` файлд `/metrics` endpoint нэмсэн.

Уг endpoint нь Prometheus-д уншигдах text exposition форматаар хэмжилтийн өгөгдлийг буцаана.

Хэмжилтийн өгөгдлийг шалгах команд:

```bash
curl http://localhost:3013/metrics
```

Анхны ажиллуулалтын үр дүн:

```text
# HELP http_requests_total Total HTTP requests
# TYPE http_requests_total counter
http_requests_total 0

# HELP http_request_duration_seconds_sum Total response duration
# TYPE http_request_duration_seconds_sum counter
http_request_duration_seconds_sum 0

# HELP http_request_duration_seconds_count Completed HTTP requests
# TYPE http_request_duration_seconds_count counter
http_request_duration_seconds_count 0
```

Ашигласан metrics:

| Metric | Төрөл | Тайлбар |
|---|---|---|
| http_requests_total | Counter | Нийт HTTP хүсэлтийн тоо |
| http_request_duration_seconds_sum | Counter | Хариу өгөх нийт хугацаа |
| http_request_duration_seconds_count | Counter | Дууссан HTTP хүсэлтийн тоо |

Эдгээр хэмжилтээр хүсэлтийн нийт тоо, секундэд ирэх хүсэлтийн хурд болон дундаж хариу өгөх хугацааг тооцоолох боломжтой.

### 7.3. Алхам 3 — Prometheus тохируулах

`prometheus.yml` файлд Intercity аппликейшнийг scrape target болгон бүртгэсэн.

Үндсэн scrape тохиргоо:

```yaml
scrape_configs:
  - job_name: "intercity"
    metrics_path: /metrics
    static_configs:
      - targets: ["app:3000"]
```

Prometheus нь аппликейшний `/metrics` endpoint-оос тогтмол хугацаанд өгөгдөл цуглуулна.

Alert дүрмийг `alert-rules.yml` файлаар тодорхойлж Prometheus тохиргоонд холбосон.

### 7.4. Алхам 4 — Бүх сервисийг ажиллуулах

JavaScript кодын синтакс шалгасан.

```bash
node --check server.js
```

Docker Compose тохиргоог шалгаж, бүх сервисийг ажиллуулсан.

```bash
docker compose -f docker-compose.yml config

docker compose -f docker-compose.yml up -d --build

docker compose -f docker-compose.yml ps
```

Ажиллуулалтын үр дүн:

| Container | Төлөв | Port |
|---|---|---|
| intercity-lab13-app-1 | Up | 3013 |
| intercity-lab13-redis-1 | Up, Healthy | 6379 |
| intercity-lab13-prometheus-1 | Up | 9090 |
| intercity-lab13-grafana-1 | Up | 3001 |

Дөрвөн сервис амжилттай ажилласан.

**Нотлох баримт:** [Docker Compose status](evidence/compose-status.txt)

### 7.5. Алхам 5 — Prometheus дээр шалгах

Prometheus-ийн веб интерфэйс рүү орсон.

http://localhost:9090/targets

Intercity аппликейшний scrape target-ийг шалгаж, metrics цуглуулах ажиллагааг баталгаажуулсан.

![Prometheus target](evidence/02_prometheus_target.png)

*Зураг 1. Prometheus дээр Intercity аппликейшний target шалгасан үр дүн.*

### 7.6. Алхам 6 — Grafana холбох

Grafana веб интерфэйс:

http://localhost:3001

Grafana-ийн Connections → Data sources хэсэгт Prometheus өгөгдлийн эх үүсвэр нэмсэн.

```text
Data source: Prometheus
URL: http://prometheus:9090
```

Save & test үйлдлээр холболтыг шалгасан.

```text
Successfully queried the Prometheus API.
```

![Grafana datasource](evidence/03_grafana_datasource.png)

*Зураг 2. Grafana болон Prometheus амжилттай холбогдсон үр дүн.*

### 7.7. Алхам 7 — Dashboard үүсгэх

Grafana дээр `Intercity Lab 13 Monitoring` нэртэй dashboard байгуулсан.

Dashboard-ийн тохиргоо:

| Тохиргоо | Утга |
|---|---|
| Dashboard title | Intercity Lab 13 Monitoring |
| Data source | Prometheus |
| Time range | Last 5 minutes |
| Auto refresh | 5 seconds |
| Panel count | 3 |

#### Panel 1 — Total HTTP Requests

Аппликейшнд ирсэн нийт HTTP хүсэлтийн тоог харуулна.

PromQL:

```promql
http_requests_total{job="intercity"}
```

Visualization: Stat

#### Panel 2 — Requests per Second

Секундэд ирэх HTTP хүсэлтийн дундаж хурдыг харуулна.

PromQL:

```promql
rate(http_requests_total{job="intercity"}[1m])
```

Visualization: Time series

#### Panel 3 — Average Response Time

Аппликейшний HTTP хүсэлт боловсруулах дундаж хугацааг харуулна.

PromQL:

```promql
rate(http_request_duration_seconds_sum{job="intercity"}[1m])
/
rate(http_request_duration_seconds_count{job="intercity"}[1m])
```

Visualization: Time series

Хүсэлтгүй үед хуваарийн утга тэг болох боломжтой тул дундаж хугацааны графикт өгөгдөлгүй хэсэг гарч болно.

![Grafana dashboard](evidence/03_grafana_dashboard.png)

*Зураг 3. Гурван panel бүхий Intercity monitoring dashboard.*

### 7.8. Алхам 8 — Alert тохируулах

Системийн ачаалал тогтоосон босгоос хэтрэхэд анхааруулга өгөх зорилгоор `HighRequestRate` нэртэй alert rule үүсгэсэн.

`alert-rules.yml`:

```yaml
groups:
  - name: intercity-alerts
    rules:
      - alert: HighRequestRate
        expr: rate(http_requests_total{job="intercity"}[1m]) > 5
        for: 15s
        labels:
          severity: warning
        annotations:
          summary: "High HTTP request rate"
          description: "More than 5 requests per second."
```

Alert-ийн нөхцөл:

| Үзүүлэлт | Утга |
|---|---|
| Alert name | HighRequestRate |
| Metric | http_requests_total |
| Rate window | 1 минут |
| Threshold | 5 req/s-ээс их |
| Duration | 15 секунд |
| Severity | warning |

Сүүлийн нэг минутын хүсэлтийн хурд секундэд 5-аас их байх нөхцөл 15 секунд үргэлжилбэл alert FIRING төлөвт шилжинэ.

## 8. Бие даалтын даалгавар — Ажиллагаатай хяналтын самбар

### 8.1. Хиймэл ачаалал үүсгэх

Intercity аппликейшний аяллын мэдээлэл болон хандалтын endpoint руу давтан HTTP хүсэлт илгээсэн.

```bash
for i in {1..300}; do
  curl -s http://localhost:3013/api/trips > /dev/null
  curl -s http://localhost:3013/api/visits > /dev/null
  sleep 0.2
done
```

Энэ команд нь бүрэн ажиллахдаа нийт 600 HTTP хүсэлт илгээнэ.

Туршилтын зорилго нь системийн ачаалал нэмэгдэх үед Prometheus-ийн metrics болон Grafana-ийн графикууд хэрхэн өөрчлөгдөж байгааг шалгах юм.

### 8.2. Туршилтын бодит үр дүн

Grafana dashboard-ийн хадгалсан screenshot-д дараах үзүүлэлтүүд ажиглагдсан.

| № | Хэмжилтийн үзүүлэлт | Ажиглагдсан үр дүн |
|---|---|---|
| 1 | Total HTTP Requests | 700 |
| 2 | Peak Requests per Second | Ойролцоогоор 8 req/s |
| 3 | Average Response Time | Ойролцоогоор 2–7.3 ms |
| 4 | Dashboard panel | 3 |
| 5 | Dashboard refresh | 5 секунд |

Нийт 700 хүсэлт гэдэг нь аппликейшн ажиллаж эхэлснээс хойших хуримтлагдсан хүсэлтийн тоо бөгөөд зөвхөн нэг ачааллын туршилтын хүсэлтийн тоо биш юм.

### 8.3. Үр дүнгийн шинжилгээ

Хиймэл ачаалал үүсгэхээс өмнө хүсэлтийн хурд бага байсан. Давтан хүсэлт илгээх үед HTTP хүсэлтийн нийт тоо нэмэгдэж, секундэд ирэх хүсэлтийн хурд өссөн.

Хариу өгөх дундаж хугацаа туршилтын эхэнд ойролцоогоор 7.3 ms байсан бөгөөд дараагийн хэмжилтүүдэд 2–3 ms орчим болж буурсан.

Ачаалал зогсоход хүсэлтийн хурд аажмаар тэг рүү буурсан. Харин нийт хүсэлтийн counter хуримтлагдсан утгаа хадгалсан.

Энэ нь Prometheus хэмжилтийн өгөгдлийг цуглуулж, Grafana түүнийг динамикаар дүрслэн харуулж байгааг баталгаажуулсан.

Уг туршилт нь monitoring ажиллагааг шалгах зориулалттай бөгөөд системийн хамгийн их хүчин чадлыг тодорхойлсон performance benchmark биш юм.

## 9. Alert туршилт

### 9.1. Хэвийн төлөв — INACTIVE

Хүсэлтийн хурд тогтоосон босгоос хэтрээгүй үед alert INACTIVE төлөвтэй байсан.

![Inactive alert](evidence/04_alert_inactive.png)

*Зураг 4. HighRequestRate alert-ийн хэвийн төлөв.*

### 9.2. Өндөр ачаалал үүсгэх

Alert-ийн ажиллагааг шалгахын тулд хүсэлт хоорондын хүлээлгийн хугацааг багасгаж, нэмэлт ачаалал үүсгэсэн.

```bash
for i in {1..600}; do
  curl -s http://localhost:3013/api/trips > /dev/null
  curl -s http://localhost:3013/api/visits > /dev/null
  sleep 0.1
done
```

Энэ команд нь бүрэн ажиллах тохиолдолд нийт 1200 хүсэлт илгээх боломжтой.

Туршилтын явцад alert идэвхжсэнийг шалгаж, ачааллын командыг Ctrl+C ашиглан зогсоосон.

Иймээс хоёр дахь туршилтаар яг 1200 хүсэлт бүрэн илгээгдсэн гэж үзээгүй.

### 9.3. Анхааруулга идэвхжсэн төлөв — FIRING

Хүсэлтийн хурд тогтоосон босгоос хэтэрч, alert FIRING төлөвт амжилттай шилжсэн.

![Firing alert](evidence/05_alert_firing.png)

*Зураг 5. Өндөр ачааллын үед HighRequestRate alert идэвхжсэн үр дүн.*

### 9.4. Alert төлөвийн шилжилт

```mermaid
stateDiagram-v2
    [*] --> INACTIVE
    INACTIVE --> PENDING: Request rate > 5
    PENDING --> FIRING: Condition holds for 15s
    PENDING --> INACTIVE: Condition becomes false
    FIRING --> INACTIVE: Condition becomes false
```

| Төлөв | Тайлбар |
|---|---|
| INACTIVE | Alert-ийн нөхцөл биелээгүй |
| PENDING | Нөхцөл биелсэн боловч хугацааны шаардлага хараахан хангагдаагүй |
| FIRING | Нөхцөл шаардлагатай хугацаанд биелсэн |

Туршилтаар INACTIVE болон FIRING төлөвийг screenshot-оор баталгаажуулсан. PENDING төлөвийн тусдаа screenshot аваагүй.

Alert-ийн дүрэм Prometheus дээр амжилттай ажилласан. Email, SMS зэрэг гадаад мэдэгдэл илгээх тохиргоо энэхүү лабораторийн хүрээнд хийгдээгүй.

## 10. Тулгарсан асуудал ба шийдэл

| № | Асуудал | Шийдэл |
|---|---|---|
| 1 | Docker Compose ажиллуулахад `empty compose file` алдаа гарсан | `-f docker-compose.yml` параметрээр тохиргооны файлыг тодорхой зааж ажиллуулсан |
| 2 | Grafana dashboard дээр No data гарсан | PromQL query, хугацааны тохиргоо болон metrics өгөгдлийг шалгасан |
| 3 | Dashboard шинэчлэгдэхгүй байсан | Last 5 minutes болон 5 секундийн auto refresh тохируулсан |
| 4 | Alert INACTIVE төлөвтэй байсан | Босгоос хэтрэх хэмжээний хиймэл ачаалал үүсгэсэн |
| 5 | Ачааллын команд terminal дээр үр дүн хэвлэхгүй байсан | `curl -s` болон `/dev/null` ашигласан тул гаралт харагдахгүй байгааг тодорхойлсон |

Docker Compose-ийн анхны алдааны үндсэн шалтгааныг бүрэн тогтоогоогүй боловч тохиргооны файлыг тодорхой зааж ажиллуулахад асуудал шийдэгдсэн.

## 11. Багийн ажлын хуваарилалт

Багийн гурван гишүүний үүргийг лабораторийн хөгжүүлэлт, monitoring тохиргоо, туршилт болон баримтжуулалтын ажлуудаар дараах байдлаар хуваарилсан.

### 11.1. Ж.Булган — B232270062

**Үүрэг:** Product Owner, Development Team

Хариуцах ажил:

- Лабораторийн шаардлага, зорилтыг тодорхойлох.
- Intercity системийн monitoring шаардлагыг боловсруулах.
- Лаборатори 8-ын аппликейшний бүтцийг судлах.
- `server.js` файлд metrics endpoint болон хэмжилтийн логик нэмэх.
- HTTP хүсэлтийн тоо, хариу өгөх хугацааг хэмжих.
- README тайланг нэгтгэх.
- GitHub repository-д лабораторийн үр дүнг нэгтгэх.

Холбогдох файлууд:

- `server.js`
- `package.json`
- `README.md`

### 11.2. Ж.Буянхишиг — B232270114

**Үүрэг:** Scrum Master, Development Team

Хариуцах ажил:

- Багийн ажлын дараалал, зохион байгуулалтыг хариуцах.
- Docker Compose орчныг бэлтгэх.
- Application, Redis, Prometheus, Grafana сервисүүдийн тохиргоог боловсруулах.
- Prometheus scrape target тохируулах.
- Docker контейнерүүдийн ажиллагааг шалгах.
- Grafana болон Prometheus-ийн холболтыг баталгаажуулах.
- Сервисүүдийн ажиллуулалтын үр дүнг баримтжуулах.

Холбогдох файлууд:

- `Dockerfile`
- `docker-compose.yml`
- `prometheus.yml`
- `evidence/compose-status.txt`
- `evidence/02_prometheus_target.png`
- `evidence/03_grafana_datasource.png`

### 11.3. Э.Бүрэнбаяр — B242270084

**Үүрэг:** Development Team

Хариуцах ажил:

- Grafana monitoring dashboard-ийн бүтэц боловсруулах.
- Total HTTP Requests panel тохируулах.
- Requests per Second panel тохируулах.
- Average Response Time panel тохируулах.
- Хиймэл ачааллын туршилт хийх.
- HighRequestRate alert дүрэм боловсруулах.
- INACTIVE болон FIRING төлөвийг шалгах.
- Dashboard болон alert-ийн үр дүнг баримтжуулах.

Холбогдох файлууд:

- `alert-rules.yml`
- `grafana/dashboard.json`
- `evidence/03_grafana_dashboard.png`
- `evidence/04_alert_inactive.png`
- `evidence/05_alert_firing.png`

### 11.4. Багийн оролцооны нэгтгэл

| Ажлын төрөл | Ж.Булган | Ж.Буянхишиг | Э.Бүрэнбаяр |
|---|---|---|---|
| Шаардлага тодорхойлох | Үндсэн | Дэмжих | Дэмжих |
| Metrics endpoint | Үндсэн | Дэмжих | Хянах |
| Docker Compose | Дэмжих | Үндсэн | Хянах |
| Prometheus тохиргоо | Дэмжих | Үндсэн | Дэмжих |
| Grafana datasource | Дэмжих | Үндсэн | Дэмжих |
| Dashboard | Дэмжих | Дэмжих | Үндсэн |
| Alert тохиргоо | Хянах | Дэмжих | Үндсэн |
| Ачааллын туршилт | Хамтарсан | Хамтарсан | Үндсэн |
| Тайлан, баримтжуулалт | Үндсэн | Дэмжих | Дэмжих |
| Эцсийн баталгаажуулалт | Хамтарсан | Хамтарсан | Хамтарсан |

Тайлбар: Үндсэн гэдэг нь тухайн ажлыг хариуцах, дэмжих гэдэг нь хэрэгжүүлэлтэд туслах, хянах гэдэг нь үр дүнг шалгах үүргийг илэрхийлнэ.

Энэхүү ажлын хуваарилалтыг багийн гишүүд бодитоор гүйцэтгэсэн ажилтайгаа тулган баталгаажуулна. Файлын холбоосууд нь багийн ажлын үр дүнг илэрхийлэх бөгөөд дангаараа хувь хүний зохиогчийн оролцоог нотлохгүй.

## 12. Лабораторийн шаардлагын биелэлт

| № | Багшийн өгсөн шаардлага | Төлөв | Нотолгоо |
|---|---|---|---|
| 1 | Docker Compose бэлтгэх | Биелсэн | docker-compose.yml |
| 2 | Metrics endpoint нэмэх | Биелсэн | server.js |
| 3 | Prometheus тохируулах | Биелсэн | prometheus.yml |
| 4 | Бүх сервисийг ажиллуулах | Биелсэн | compose-status.txt |
| 5 | Prometheus дээр шалгах | Биелсэн | 02_prometheus_target.png |
| 6 | Grafana холбох | Биелсэн | 03_grafana_datasource.png |
| 7 | Dashboard үүсгэх | Биелсэн | 03_grafana_dashboard.png |
| 8 | Alert тохируулах | Биелсэн | alert-rules.yml |
| 9 | Хоёроос доошгүй metric цуглуулах | Биелсэн | /metrics |
| 10 | Гурваас доошгүй panel үүсгэх | Биелсэн | dashboard.json |
| 11 | Хиймэл ачаалал үүсгэх | Биелсэн | Dashboard screenshot |
| 12 | Alert идэвхжүүлэх | Биелсэн | 05_alert_firing.png |
| 13 | Богино тайлбар, нотлох баримт | Биелсэн | README.md, evidence/ |

## 13. Төслийг дахин ажиллуулах заавар

### 13.1. Repository татах

```bash
git clone https://github.com/Buyka1108/intercity-transport-delivery.git

cd intercity-transport-delivery

git checkout lab13-monitoring

cd lab13
```

### 13.2. Docker Compose ажиллуулах

```bash
docker compose -f docker-compose.yml up -d --build
```

### 13.3. Сервисийн төлөв шалгах

```bash
docker compose -f docker-compose.yml ps
```

### 13.4. Аппликейшн болон metrics шалгах

```bash
curl http://localhost:3013/health

curl http://localhost:3013/api/trips

curl http://localhost:3013/metrics
```

### 13.5. Grafana dashboard импортлох

1. http://localhost:3001 хаягаар Grafana руу нэвтрэх.
2. Connections → Data sources хэсэгт Prometheus нэмэх.
3. Prometheus URL-д `http://prometheus:9090` гэж тохируулах.
4. Save & test дарах.
5. Dashboards → New → Import хэсэгт орох.
6. `grafana/dashboard.json` файлыг импортлох.
7. Шаардлагатай бол Prometheus datasource-ийг дахин сонгох.
8. Last 5 minutes болон 5s refresh тохируулах.
9. Хиймэл ачааллын командыг ажиллуулах.

Dashboard тохиргоо: [dashboard.json](grafana/dashboard.json)

### 13.6. Alert шалгах

http://localhost:9090/alerts

Өндөр ачааллын туршилт ажиллуулж HighRequestRate alert FIRING төлөвт шилжихийг шалгана.

### 13.7. Сервисүүдийг зогсоох

```bash
docker compose -f docker-compose.yml down
```

## 14. AI хэрэгслийн ашиглалт

Лабораторийн ажлын хүрээнд ChatGPT-г дараах зорилгоор туслах хэрэгсэл болгон ашигласан.

- Metrics endpoint хэрэгжүүлэх код боловсруулах.
- Docker Compose тохиргоо боловсруулах.
- Prometheus болон Grafana-ийн тохиргоог тайлбарлуулах.
- PromQL query боловсруулах.
- Алдаа оношлох, шийдвэрлэх.
- README тайлангийн бүтэц, тайлбар боловсруулах.

AI-ийн санал болгосон шийдлүүдийг локал Docker орчинд ажиллуулж, бодит үр дүнгээр шалгасан.

Тайланд ашигласан хүсэлтийн тоо, график болон alert-ийн төлөв нь бодит туршилтын үр дүн бөгөөд зохиомол хэмжилтийн өгөгдөл ашиглаагүй.

## 15. Дүгнэлт

Энэхүү лабораторийн ажлаар Intercity системд Prometheus болон Grafana ашигласан monitoring шийдлийг хэрэгжүүлсэн.

Docker Compose ашиглан Application, Redis, Prometheus, Grafana гэсэн дөрвөн сервисийг нэг орчинд амжилттай ажиллуулж, аппликейшний `/metrics` endpoint-оос хэмжилтийн өгөгдөл цуглуулсан.

Grafana дээр нийт HTTP хүсэлтийн тоо, секундэд ирэх хүсэлтийн хурд болон дундаж хариу өгөх хугацааг харуулсан гурван panel бүхий хяналтын самбар байгуулсан.

Хиймэл ачааллын туршилтын үед нийт 700 хүсэлт, ойролцоогоор 8 req/s оргил хурд, 2–7.3 ms орчим дундаж хариу өгөх хугацааны утгууд ажиглагдсан.

Мөн хүсэлтийн хурд тогтоосон босгоос хэтрэхэд HighRequestRate alert FIRING төлөвт амжилттай шилжсэн.

Ингэснээр системийн ажиллагааг бодит хугацаанд хянах, ачааллын өөрчлөлтийг илрүүлэх, хэвийн бус нөхцөлд анхааруулга үүсгэх боломжтой болсон.

Цаашид HTTP алдааны хувь, CPU, санах ойн хэрэглээ, Redis-ийн ажиллагааны metrics болон Alertmanager ашигласан мэдэгдлийн системийг нэмж хөгжүүлэх боломжтой.

## 16. Ашигласан эх сурвалж

1. Багшийн өгсөн Лаборатори 13 — Prometheus, Grafana ашиглан хяналтын самбар байгуулах удирдамж.
2. Prometheus Documentation — https://prometheus.io/docs/
3. Prometheus Querying Basics — https://prometheus.io/docs/prometheus/latest/querying/basics/
4. Grafana Documentation — https://grafana.com/docs/grafana/latest/
5. Docker Compose Documentation — https://docs.docker.com/compose/
6. Node.js Documentation — https://nodejs.org/docs/latest-v22.x/api/
7. Intercity төслийн GitHub repository — https://github.com/Buyka1108/intercity-transport-delivery

---

**Баг 15 — Intercity**

**CS316 — Программ хангамж хөгжүүлэлтийн процесс**

**Лаборатори 13 — Monitoring and Alerting**