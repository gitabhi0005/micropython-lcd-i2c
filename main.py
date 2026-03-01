from machine import Pin, I2C, UART
from time import sleep
from i2c_lcd import I2cLcd
import dht

# ==== I2C LCD Setup ====
i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=100000)
devices = i2c.scan()
if not devices:
    print("No I2C devices found!")
    while True:
        sleep(1)

I2C_ADDR = devices[0]
lcd = I2cLcd(i2c, I2C_ADDR, 2, 16)

# ==== UART Setup ====
uart = UART(1, baudrate=9600, tx=Pin(4), rx=Pin(5))

# ==== DHT Sensor Setup ====
dht_sensor = dht.DHT22(Pin(15))  # Change pin if needed

# ==== Variables ====
data_lines = [
    "CPU : --°C",
    "GPU : --°C",
    "SSD : --°C",
    "Temp : --°C",
    "Humidity : --%"
]

lcd.clear()
lcd.putstr("Waiting for data...")

def update_dht():
    """Read temperature & humidity from DHT sensor"""
    try:
        dht_sensor.measure()
        t = dht_sensor.temperature()
        h = dht_sensor.humidity()
        data_lines[3] = f"Temp : {t:.1f}\xDFC"
        data_lines[4] = f"Humidity : {h:.1f}%"
    except:
        data_lines[3] = "Temp Error"
        data_lines[4] = "Humidity Error"

def log_uart(data):
    """Append UART data to log file"""
    try:
        with open("uart_log.txt", "a") as f:
            f.write(data + "\n")
    except:
        pass

while True:
    # Check for new UART data
    if uart.any():
        raw = uart.read()
        try:
            text = raw.decode('utf-8').strip()
        except UnicodeError:
            text = raw.decode('latin-1').strip()

        text = text.replace("°C", "\xDF" + "C")
        log_uart(text)

        incoming = text.split("\n")
        for i in range(min(len(incoming), 3)):
            data_lines[i] = incoming[i]

    # Update DHT values
    update_dht()

    # Cycle through all values one at a time
    for line in data_lines:
        lcd.clear()
        lcd.putstr(line)
        sleep(2)
