from lcd_api import LcdApi
from machine import I2C
import time

class I2cLcd(LcdApi):
    def __init__(self, i2c, i2c_addr, num_lines, num_columns):
        self.i2c = i2c
        self.i2c_addr = i2c_addr
        self.num_lines = num_lines
        self.num_columns = num_columns
        self.backlight = 0x08
        self.ENABLE = 0b00000100
        time.sleep_ms(20)
        self._write_byte(0x30)
        time.sleep_ms(5)
        self._write_byte(0x30)
        time.sleep_ms(1)
        self._write_byte(0x30)
        self._write_byte(0x20)
        self._write_command(0x28)
        self._write_command(0x08)
        self._write_command(0x01)
        time.sleep_ms(2)
        self._write_command(0x06)
        self._write_command(0x0C)

    def _write_byte(self, data):
        self.i2c.writeto(self.i2c_addr, bytes([data | self.backlight]))
        self._toggle_enable(data)

    def _toggle_enable(self, data):
        time.sleep_us(500)
        self.i2c.writeto(self.i2c_addr, bytes([data | self.ENABLE | self.backlight]))
        time.sleep_us(500)
        self.i2c.writeto(self.i2c_addr, bytes([(data & ~self.ENABLE) | self.backlight]))
        time.sleep_us(500)

    def _write_command(self, cmd):
        self._write_byte(cmd & 0xF0)
        self._write_byte((cmd << 4) & 0xF0)

    def putchar(self, char):
        val = ord(char)
        self._write_byte((val & 0xF0) | 0x01)
        self._write_byte(((val << 4) & 0xF0) | 0x01)

    def move_to(self, col, row):  # ✅ This is the missing part
        row_offsets = [0x00, 0x40, 0x14, 0x54]
        self._write_command(0x80 | (col + row_offsets[row]))
