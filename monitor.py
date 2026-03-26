from service_monitor import monitor_services
from drift_detector import detect_drift
from alert import send_alert

import requests
import datetime
import time
import subprocess

PROM_URL = "http://localhost:9090/api/v1/query"
API = "http://127.0.0.1:8000/predict"

last_state = None   # ✅ Better initialization


def get_metric(query):
    try:
        r = requests.get(PROM_URL, params={"query": query})
        data = r.json()

        if not data['data']['result']:
            return None

        return float(data['data']['result'][0]['value'][1])
    except:
        return None


def get_metrics():
    cpu = get_metric('100 - (avg(rate(windows_cpu_time_total{mode="idle"}[2m])) * 100)')
    total_mem = get_metric('windows_memory_physical_total_bytes')
    free_mem = get_metric('windows_memory_physical_free_bytes')

    if cpu is None or total_mem is None or free_mem is None:
        return None

    used_mem = total_mem - free_mem
    return cpu, used_mem


def get_top_process():
    try:
        r = requests.get(PROM_URL, params={
            "query": 'topk(1, rate(windows_process_cpu_time_total[2m]))'
        })
        data = r.json()

        if data['data']['result']:
            return data['data']['result'][0]['metric'].get('process', 'unknown')
    except:
        pass

    return "unknown"


while True:
    metrics = get_metrics()

    if not metrics:
        print("Metrics not available...")
        time.sleep(30)
        continue

    cpu, memory = metrics
    hour = datetime.datetime.now().hour

    try:
        r = requests.get(API, params={
            "cpu": cpu,
            "memory": memory,
            "hour": hour
        })

        result = r.json()
        anomaly = result["anomaly"]
    except:
        print("Model API not reachable...")
        time.sleep(30)
        continue

    print(f"CPU={cpu:.2f}, MEM={memory}, Anomaly={anomaly}")

    # 🚨 FIRING ALERT
    if anomaly == -1 and last_state != "alert":
        process = get_top_process()

        msg = f"""
🚨 ANOMALY DETECTED

CPU: {cpu:.2f}%
Memory: {memory}
Top Process: {process}
Time: {datetime.datetime.now()}
"""
        send_alert(msg)
        last_state = "alert"

    # ✅ RESOLVED ALERT
    elif anomaly == 1 and last_state == "alert":
        msg = f"""
✅ RESOLVED

System back to normal
CPU: {cpu:.2f}%
Memory: {memory}
"""
        send_alert(msg)
        last_state = "normal"

    # ⚠️ DRIFT DETECTION + AUTO RETRAIN
    try:
        if detect_drift(cpu, memory):
            print("⚠️ Drift detected")

            send_alert("⚠️ DRIFT DETECTED: Retraining model...")

            subprocess.run(["python", "train_model.py"])

            send_alert("✅ Model retrained successfully")

    except Exception as e:
        print("Drift detection error:", e)

    # 🔄 SERVICE MONITORING (AUTO-HEALING)
    try:
        monitor_services()
    except Exception as e:
        print("Service monitoring error:", e)

    time.sleep(60)