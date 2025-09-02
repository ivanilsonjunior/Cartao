import network
import time
import config

ssid = config.wifi_ssid
password = config.wifi_password

def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    
    if not wlan.isconnected():
        print('Connecting to network...')
        wlan.connect(ssid, password)
        while not wlan.isconnected():
            time.sleep(1)
    
    print('Connected to Wi-Fi!')
    print('Network config:', wlan.ifconfig())

connect_wifi()

import ntptime
try:
    ntptime.settime()
    print("Time synchronized successfully!")
except Exception as e:
    print(f"Error synchronizing time: {e}")