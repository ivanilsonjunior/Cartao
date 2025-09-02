from machine import SPI, Pin
import sdcard, os
from machine import ADC
import config
import wifi
from umqtt.simple import MQTTClient
import json


class Sensor:
    def __init__(self):
        self.temp_sensor = ADC(4)

    def read_internal_temperature(self):
        # Read the raw ADC value
        adc_value = self.temp_sensor.read_u16()
        # Convert ADC value to voltage
        voltage = adc_value * (3.3 / 65535.0)
        # Temperature calculation based on sensor characteristics
        temperature_celsius = 27 - (voltage - 0.706) / 0.001721
        return str(temperature_celsius)



class MQTTConnection:
    def __init__(self):
        # MQTT Parameters
        self.MQTT_SERVER = config.mqtt_server
        self.MQTT_PORT = 0
        self.MQTT_USER = config.mqtt_username
        self.MQTT_PASSWORD = config.mqtt_password
        self.MQTT_CLIENT_ID = b"EmbarcaTest"
        self.MQTT_KEEPALIVE = 7200
        self.MQTT_SSL = False   # set to False if using local Mosquitto MQTT broker
        self.MQTT_SSL_PARAMS = {'server_hostname': self.MQTT_SERVER}
        self.client = self.connect_mqtt()

    def connect_mqtt(self):
        try:
            client = MQTTClient(client_id=self.MQTT_CLIENT_ID,
                            server=self.MQTT_SERVER,
                            port=self.MQTT_PORT,
                            user=self.MQTT_USER,
                            password=self.MQTT_PASSWORD,
                            keepalive=self.MQTT_KEEPALIVE,
                            ssl=self.MQTT_SSL,
                            ssl_params=self.MQTT_SSL_PARAMS)
            client.connect()
            return client
        except Exception as e:
            print('Error connecting to MQTT:', e)
            raise  # Re-raise the exception to see the full traceback
    
    def publish_mqtt(self, topic, value):
        self.client.publish(topic, value)
        print(topic)
        print(value)
        print("Publish Done")

    def enviar_dados(self, topico, valor):
        self.publish_mqtt(topico, str(valor))



class CartaumSD:
    def __init__(self):
        # SPI Configuration
        self.SPI_BUS = 0
        self.SCK_PIN = 18
        self.MOSI_PIN = 19
        self.MISO_PIN = 16
        self.CS_PIN = 17
        self.SD_MOUNT_PATH = '/'
        
        try:
            # Initialize SPI communication
            self.spi = SPI(self.SPI_BUS, 
                         sck=Pin(self.SCK_PIN), 
                         mosi=Pin(self.MOSI_PIN), 
                         miso=Pin(self.MISO_PIN))
            self.cs = Pin(self.CS_PIN)
            self.sd = sdcard.SDCard(self.spi, self.cs)
            # Mount microSD card
            os.mount(self.sd, self.SD_MOUNT_PATH)
            print("SD Card mounted successfully")
        except Exception as e:
            print('Error initializing SD card:', e)
            raise

    def save_json(self, data_dict, filename):
        """
        Save a dictionary as JSON file to SD card
        
        Args:
            data_dict (dict): Dictionary to save
            filename (str): Name of the file (with or without .json extension)
        """
        try:
            # Ensure filename has .json extension
            if not filename.endswith('.json'):
                filename += '.json'
            
            # Create full file path
            file_path = self.SD_MOUNT_PATH + filename
            
            # Convert dict to JSON string and save
            with open(file_path, 'w') as file:
                json.dump(data_dict, file)
            print(f"Data saved successfully to {filename}")
            
            return True
        except Exception as e:
            print(f'Error saving JSON file: {e}')
            return False

    def list_files(self):
        """List all files in the SD card root directory"""
        try:
            return os.listdir(self.SD_MOUNT_PATH)
        except Exception as e:
            print(f'Error listing files: {e}')
            return []



##################
##
## Dá p colocar num loop
##
##################
cartao = CartaumSD()
sensor = Sensor()
mqtt_conn = MQTTConnection()
temp_atual = sensor.read_internal_temperature()

try:
    cartaum_sd = CartaumSD()
    # Save temperature data to SD card as JSON
    temperatura = {"temperatura":temp_atual}
    cartaum_sd.save_json(temperatura, "temperatura.json")
    
except Exception as e:
    print('Error:', e)

mqtt_conn.enviar_dados("ha/Embarcateste/temperatura", temp_atual)

