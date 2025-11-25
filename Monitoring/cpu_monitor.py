from prometheus_client import start_http_server, Gauge
import psutil
import time

cpu_usage_gauge = Gauge("cpu_usage_percent", "CPU usage in percent")

def get_cpu_usage():
    return psutil.cpu_percent(interval=1)

if __name__ == "__main__":
    start_http_server(8000)
    print("CPU monitor running on http://localhost:8000")

    while True:
        cpu = get_cpu_usage()
        cpu_usage_gauge.set(cpu)
        time.sleep(1)
