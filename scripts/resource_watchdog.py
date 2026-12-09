
import subprocess
import json
import logging
import time

# Configure logging
logging.basicConfig(
    filename="logs/resource_watchdog.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

CPU_LIMIT = 70.0
MEMORY_LIMIT = 80.0

def monitor_resources():
    try:
        result = subprocess.run(
            ["docker", "stats", "--no-stream", "--format", "{{json .}}"],
            capture_output=True,
            text=True,
            check=True
        )

        for line in result.stdout.strip().splitlines():
            container = json.loads(line)

            name = container["Name"]
            cpu = float(container["CPUPerc"].replace("%", ""))
            memory = float(
                container["MemPerc"].replace("%", "")
            )

            print(
                f"{name}: CPU={cpu:.2f}%, "
                f"Memory={memory:.2f}%"
            )

            logging.info(
                "%s: CPU=%.2f%%, Memory=%.2f%%",
                name, cpu, memory
            )

            if cpu > CPU_LIMIT:
                logging.warning(
                    "%s has high CPU usage: %.2f%%",
                    name, cpu
                )
                print(f"WARNING: High CPU usage in {name}")

            if memory > MEMORY_LIMIT:
                logging.warning(
                    "%s has high memory usage: %.2f%%",
                    name, memory
                )
                print(f"WARNING: High memory usage in {name}")

    except (subprocess.CalledProcessError, json.JSONDecodeError,
            KeyError, ValueError) as error:
        logging.error("Monitoring failed: %s", error)
        print("Monitoring failed:", error)


if __name__ == "__main__":
    print("GreenOps Resource Watchdog Started")
    monitor_resources()
