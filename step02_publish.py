import paho.mqtt.client as mqtt
import json
import os
import uuid
from datetime import datetime

# --- MQTT Settings ---
broker_address = "broker.hivemq.com"
port = 1883

topic_binary = "binaryChunks"
topic_json   = "telemetry/data"

folder_path = "had-temp"
CHUNK_SIZE = 100 * 1024  # 100KB


def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT Broker!" if rc == 0 else f"Failed to connect, rc={rc}")


def on_publish(client, userdata, mid):
    print(f"Published (mid={mid})")


client = mqtt.Client(
    client_id="python_publisher",
    callback_api_version=mqtt.CallbackAPIVersion.VERSION1,
)
client.on_connect = on_connect
client.on_publish = on_publish


# ----------------------------------------------------
# 画像バイナリチャンク送信
# ----------------------------------------------------
def send_file_binary_chunks(filepath):
    filename = os.path.basename(filepath)
    message_id = str(uuid.uuid4())

    with open(filepath, "rb") as f:
        data = f.read()

    total_size = len(data)
    total_chunks = (total_size + CHUNK_SIZE - 1) // CHUNK_SIZE

    print(f"\n--- Sending {filename} ---")

    for idx in range(total_chunks):
        start = idx * CHUNK_SIZE
        end = start + CHUNK_SIZE
        chunk_bytes = data[start:end]

        header = {
            "message_id": message_id,
            "filename": filename,
            "chunk_index": idx,
            "total_chunks": total_chunks,
            "timestamp": datetime.now().isoformat(),
            "chunk_size": len(chunk_bytes),
        }

        payload = json.dumps(header).encode("utf-8") + b"\n" + chunk_bytes

        info = client.publish(topic_binary, payload=payload, qos=1)
        info.wait_for_publish()

        print(f"  Sent chunk {idx+1}/{total_chunks} ({len(chunk_bytes)} bytes)")


# ----------------------------------------------------
# 車速・緯度・経度・時刻を JSON で送信
# ----------------------------------------------------
def send_telemetry(speed, lat, lon):
    telemetry = {
        "speed": speed,
        "latitude": lat,
        "longitude": lon,
        "timestamp": datetime.now().isoformat(),
    }

    payload = json.dumps(telemetry, ensure_ascii=False)
    info = client.publish(topic_json, payload=payload, qos=1)
    info.wait_for_publish()

    print(f"Telemetry sent: {payload}")


# ----------------------------------------------------
# メイン処理
# ----------------------------------------------------
def main():
    client.connect(broker_address, port, 60)
    client.loop_start()

    # ① telemetry を先に送る（いつでも可）
    send_telemetry(
        speed=35.2,
        lat=35.6895,
        lon=139.6917,
    )

    # ② had-temp 内の PNG を全部送信
    for fname in sorted(os.listdir(folder_path)):
        if fname.lower().endswith(".png"):
            send_file_binary_chunks(os.path.join(folder_path, fname))

    client.loop_stop()
    client.disconnect()
    print("\nAll data sent. Disconnected.")


if __name__ == "__main__":
    main()
