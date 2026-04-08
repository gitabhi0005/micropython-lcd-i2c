import time
import shutil
import psutil
import serial

# =========================
# CONFIG
# =========================
SERIAL_PORT = "COM8"   # Change this to your actual USB-TTL COM port
BAUD_RATE = 9600
SEND_INTERVAL = 2      # seconds

# =========================
# SERIAL OPEN
# =========================
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    print(f"Connected to {SERIAL_PORT} at {BAUD_RATE} baud")
except Exception as e:
    print("Could not open serial port:", e)
    raise SystemExit

# =========================
# HELPERS
# =========================
def get_cpu_usage():
    try:
        return psutil.cpu_percent(interval=0.5)
    except:
        return None

def get_ram_usage():
    try:
        return psutil.virtual_memory().percent
    except:
        return None

def get_disk_usage():
    try:
        disk = shutil.disk_usage("C:\\")
        used_percent = (disk.used / disk.total) * 100
        return used_percent
    except:
        return None

def build_lines():
    cpu = get_cpu_usage()
    ram = get_ram_usage()
    ssd = get_disk_usage()

    # GPU value placeholder
    gpu = None

    cpu_line = f"CPU:{cpu:.1f}%" if cpu is not None else "CPU:NA"
    gpu_line = f"GPU:{gpu:.1f}%" if gpu is not None else "GPU:NA"
    ssd_line = f"SSD:{ssd:.1f}%" if ssd is not None else "SSD:NA"
    ram_line = f"RAM:{ram:.1f}%" if ram is not None else "RAM:NA"

    return [cpu_line, gpu_line, ssd_line, ram_line]

# =========================
# MAIN LOOP
# =========================
try:
    while True:
        lines = build_lines()

        # Pico code uses CPU/GPU/SSD.
        # RAM is extra and will still be visible in serial log if needed.
        message = "\n".join(lines[:3]) + "\n"

        ser.write(message.encode("utf-8"))

        print("Sent:")
        print(message)

        time.sleep(SEND_INTERVAL)

except KeyboardInterrupt:
    print("Stopped by user.")

except Exception as e:
    print("Error while sending:", e)

finally:
    ser.close()