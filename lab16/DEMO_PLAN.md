# Амьд демогийн төлөвлөгөө

## Урьдчилсан бэлтгэл
Windows CMD, Docker Desktop, GitHub Actions нээлттэй байна. Repository root дээр ажиллана.

```cmd
cd /d C:\Users\Bbuyk\intercity-transport-delivery
git branch --show-current
cd lab12
python -B -m unittest discover -v
cd ..\lab13
docker compose up -d --build
docker compose ps
curl http://localhost:3013/health
start http://localhost:3013
start http://localhost:9090/targets
start http://localhost:3001
```
Grafana-д Prometheus datasource URL http://prometheus:9090 тохируулж, lab13/grafana/dashboard.json импортлоно. Гурван panel харагдсаны дараа screenshot авна.

## CI демо
Root дээр `code .` нээж .github/workflows/ci.yml-д Run tests-ийн дараа дараах step нэмэх саналтай (одоогоор хэрэгжүүлээгүй):
```yaml
      - name: Run Lab 12 AI review tests
        working-directory: lab12
        run: python -B -m unittest discover -v
```
```cmd
 git add .github/workflows/ci.yml
 git commit -m "Add Lab 12 regression tests to CI"
 git push -u origin lab16-final-demo
```
Actions дээр run нээж тест, lint, audit үр дүнг харуулна. Амжилттай бол screenshot evidence/ci-success.png. Алдаа гарвал log шалгана; ногоон гэж урьдчилан зарлахгүй. Автомат CD байхгүй; Docker Compose нь тусдаа локал deployment.

## Monitoring
Веб дээр мэдээлэл шинэчилж /metrics болон Prometheus target харуулна. Grafana график, өмнөх FIRING нотолгоог үзүүлнэ. 5–7 минутын нийт хугацаанд CI дуусахгүй бол өмнөх амжилттай run-ыг нөөц болгон үзүүлж шинэ run хүлээгдэж буйг хэлнэ.
