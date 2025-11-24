import paho.mqtt.client as mqtt
import base64
import json
import os
from datetime import datetime

import numpy as np
from PIL import Image

# --- MQTT Settings ---
broker_address = "broker.hivemq.com"
port = 1883
topic = "yolo/data"

# --- Data to be sent ---
image_path = "image.png"
if not os.path.exists(image_path):
    raise FileNotFoundError(f"{image_path} が見つかりません")

# Load image as numpy array
image = Image.open(image_path).convert("RGB")
image_array = np.array(image, dtype=np.uint8)

# Serialize numpy array
array_bytes = image_array.tobytes()
encoded_image = base64.b64encode(array_bytes).decode("utf-8")

data = {
    "filename": os.path.basename(image_path),
    "dtype": str(image_array.dtype),
    "shape": list(image_array.shape),
    "image": encoded_image,
    "timestamp": datetime.now().isoformat(),
}

payload = json.dumps(data, separators=(",", ":"))  # 送信サイズを僅かに削減

def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT Broker!" if rc == 0 else f"Failed to connect, rc={rc}")

def on_publish(client, userdata, mid):
    print(f"Message Published to topic {topic}, mid={mid}")

# ★ キーワード引数で指定（paho-mqtt v2想定）
client = mqtt.Client(client_id="python_publisher",
                     callback_api_version=mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_publish = on_publish

try:
    client.connect(broker_address, port, 60)
    client.loop_start()
    # QoS=1にして確実性を上げる
    info = client.publish(topic, payload=payload, qos=1)
    info.wait_for_publish()
    client.loop_stop()
    client.disconnect()
    print("Disconnected from MQTT Broker.")
except Exception as e:
    print(f"An error occurred: {e}")
