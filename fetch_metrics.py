import requests
import pandas as pd
import time

PROM_URL = "http://localhost:9090/api/v1/query"

def get_metric(query):
    r = requests.get(PROM_URL, params={"query": query})
    data = r.json()
    
    if not data['data']['result']:
        return None
    
    return float(data['data']['result'][0]['value'][1])

def fetch():
    cpu = get_metric('100 - (avg(rate(windows_cpu_time_total{mode="idle"}[2m])) * 100)')
    
    total_mem = get_metric('windows_memory_physical_total_bytes')
    free_mem = get_metric('windows_memory_physical_free_bytes')

    if cpu is None or total_mem is None or free_mem is None:
        print("Metric not available yet...")
        return None

    used_mem = total_mem - free_mem

    return {
        "cpu": cpu,
        "memory": used_mem,
        "time": pd.Timestamp.now()
    }

data = []

for _ in range(50):
    m = fetch()
    
    if m:
        data.append(m)
        print("Collected:", m)
    
    time.sleep(10)

df = pd.DataFrame(data)
df.to_csv("metrics.csv", index=False)
print("Data saved")