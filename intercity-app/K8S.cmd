@echo off
cd /d "%~dp0.."
if not exist intercity-app\evidence\k8s mkdir intercity-app\evidence\k8s
minikube start --driver=docker --cpus=2 --memory=3072 || exit /b 1
docker build -t intercity-app:local -f intercity-app/Dockerfile . || exit /b 1
minikube image load intercity-app:local || exit /b 1
kubectl --context=minikube apply -f intercity-app/k8s/intercity.yaml || exit /b 1
kubectl --context=minikube -n intercity-mvp rollout restart deployment/intercity-api || exit /b 1
kubectl --context=minikube -n intercity-mvp rollout status deployment/intercity-api --timeout=180s || exit /b 1
kubectl --context=minikube -n intercity-mvp rollout status deployment/intercity-web --timeout=180s || exit /b 1
kubectl --context=minikube -n intercity-mvp get pods,svc,pvc -o wide > intercity-app\evidence\k8s\before.txt
for /f "delims=" %%p in ('kubectl --context=minikube -n intercity-mvp get pods -l app^=intercity-web -o name') do if not defined POD set "POD=%%p"
if not defined POD exit /b 1
kubectl --context=minikube -n intercity-mvp delete %POD% || exit /b 1
kubectl --context=minikube -n intercity-mvp rollout status deployment/intercity-web --timeout=180s || exit /b 1
kubectl --context=minikube -n intercity-mvp wait --for=condition=Ready pod -l app=intercity-web --timeout=180s || exit /b 1
kubectl --context=minikube -n intercity-mvp get pods,svc,pvc -o wide > intercity-app\evidence\k8s\after.txt
echo Open http://localhost:8081 in your browser. Press Ctrl+C to stop forwarding.
kubectl --context=minikube -n intercity-mvp port-forward service/intercity-web 8081:8080
