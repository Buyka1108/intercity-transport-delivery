import csv
from statistics import mean

with open("deployment-data.csv", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

total = len(rows)
failed = [r for r in rows if r["status"] == "Failed"]
days = 30

frequency = total / days * 7
lead_time = mean(float(r["lead_time_hours"]) for r in rows)
failure_rate = len(failed) / total * 100
restore_time = mean(float(r["restore_hours"]) for r in failed)

print("INTERCITY - LAB 14 DORA METRICS")
print("=" * 45)
print("Dataset: Synthetic training data")
print(f"Observation period: {days} days")
print(f"Total deployments: {total}")
print(f"Successful deployments: {total - len(failed)}")
print(f"Failed deployments: {len(failed)}")
print("-" * 45)
print(f"Deployment Frequency: {frequency:.2f} deploys/week")
print(f"Lead Time for Changes: {lead_time:.2f} hours")
print(f"Change Failure Rate: {failure_rate:.2f}%")
print(f"Time to Restore: {restore_time:.2f} hours")
