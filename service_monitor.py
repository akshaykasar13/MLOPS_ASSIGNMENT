import subprocess
import json
from alert import send_alert


# 🔹 Get all services
def get_services():
    cmd = 'powershell "Get-Service | Select-Object Name,Status,StartType | ConvertTo-Json -Depth 2"'
    result = subprocess.run(cmd, capture_output=True, text=True)

    try:
        services = json.loads(result.stdout)

        # Handle single object case
        if isinstance(services, dict):
            services = [services]

        return services

    except Exception as e:
        print("Error parsing services:", e)
        return []


# 🔹 Restart service
def restart_service(service_name):
    cmd = f'powershell "Start-Service -Name {service_name}"'
    subprocess.run(cmd, capture_output=True, text=True)


# 🔹 Get reason from Event Logs
def get_service_event(service_name):
    cmd = [
        "powershell.exe",
        "-Command",
        f"""
        Get-WinEvent -LogName System |
        Where-Object {{$_.Id -in 7036,7040}} |
        Select-Object -First 20 |
        ConvertTo-Json -Depth 3
        """
    ]

    result = subprocess.run(cmd, capture_output=True, text=True, shell=False)

    try:
        events = json.loads(result.stdout)

        if isinstance(events, dict):
            events = [events]

        for e in events:
            msg = str(e.get("Message", ""))
            if service_name in msg:
                return msg

    except Exception as e:
        print("Error reading event logs:", e)

    return "Unknown reason"

# 🔹 Main monitoring logic
def monitor_services():
    services = get_services()

    for svc in services:
        name = svc.get("Name")
        status = svc.get("Status")
        start_type = svc.get("StartType")

        print(svc)  # Debug

        # 🚨 STOPPED SERVICE (4 = Stopped, 2 = Automatic)
        if status == 4 and start_type == 2:
            print(f"Detected stopped service: {name}")

            reason = get_service_event(name)

            msg = f"""
🚨 SERVICE STOPPED

Service: {name}
Reason: {reason}
Action: Attempting restart...
"""
            send_alert(msg)

            restart_service(name)

            msg2 = f"""
🔄 SERVICE RESTARTED

Service: {name}
"""
            send_alert(msg2)

        # ⚠️ DISABLED SERVICE (4 = Disabled)
        if start_type == 4:
            msg = f"""
⚠️ SERVICE DISABLED

Service: {name}
"""
            send_alert(msg)


# 🔹 Run standalone test
if __name__ == "__main__":
    monitor_services()