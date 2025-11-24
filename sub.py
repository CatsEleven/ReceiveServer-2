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

# --- Directory for saving images ---
save_dir = "mqtt"
os.makedirs(save_dir, exist_ok=True)

# --- MQTT Callbacks (VERSION1シグネチャ) ---
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected to MQTT Broker!")
        # QoS=1で購読
        client.subscribe(topic, qos=1)
        print(f"Subscribed to: {topic}")
    else:
        print(f"Failed to connect, rc={rc}")

def on_message(client, userdata, msg):
    print(f"Received message from topic: {msg.topic}")
    try:
        # Decode payload
        data = json.loads(msg.payload.decode("utf-8"))

        # Extract payload components
        image_data = data.get("image")
        dtype = data.get("dtype")
        shape = data.get("shape")

        # Print metadata except for raw image data
        printable_data = {k: v for k, v in data.items() if k != "image"}
        print("--- Received Data ---")
        print(json.dumps(printable_data, indent=4, ensure_ascii=False))
        print("---------------------\n")

        if image_data and dtype and shape:
            # Reconstruct numpy array
            image_bytes = base64.b64decode(image_data)
            try:
                array = np.frombuffer(image_bytes, dtype=np.dtype(dtype)).reshape(shape)
            except (TypeError, ValueError) as array_error:
                print(f"Failed to reconstruct numpy array: {array_error}")
                return

            # Convert array back to image and save
            image = Image.fromarray(array)
            base_name = os.path.splitext(data.get("filename", "image.png"))[0]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            file_path = os.path.join(save_dir, f"{base_name}_{timestamp}.png")
            image.save(file_path)
            print(f"Image saved to: {file_path}")
        else:
            print("Incomplete image data in payload.")

    except json.JSONDecodeError:
        print("Error decoding JSON")
    except Exception as e:
        print(f"An error occurred: {e}")

# ★ キーワード引数で指定（paho-mqtt v2想定）
client = mqtt.Client(client_id="python_subscriber",
                     callback_api_version=mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message

try:
    client.connect(broker_address, port, 60)
    client.loop_forever()
except KeyboardInterrupt:
    print("Subscriber stopped.")
    client.disconnect()
except Exception as e:
    print(f"An error occurred: {e}")
    client.disconnect()
