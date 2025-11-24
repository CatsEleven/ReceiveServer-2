import paho.mqtt.client as mqtt
import json
import os

# 保存先
output_dir = "received_images"
os.makedirs(output_dir, exist_ok=True)

# チャンク保存用
buffer = {}   # message_id : { "filename": str, "chunks": dict, "total": int }

# MQTT settings
broker_address = "broker.hivemq.com"
port = 1883
topic_binary = "binaryChunks"
topic_json   = "telemetry/data"


# ---------------------------------------
# バイナリ画像チャンクの処理
# ---------------------------------------
def handle_binary_chunk(payload: bytes):
    # JSON とバイナリの分離
    header_raw, chunk_bytes = payload.split(b"\n", 1)

    header = json.loads(header_raw.decode("utf-8"))

    message_id = header["message_id"]
    filename = header["filename"]
    idx = header["chunk_index"]
    total = header["total_chunks"]

    # バッファ初期化
    if message_id not in buffer:
        buffer[message_id] = {
            "filename": filename,
            "total": total,
            "chunks": {}
        }

    # チャンク保存
    buffer[message_id]["chunks"][idx] = chunk_bytes

    print(f"Received chunk {idx+1}/{total} for {filename}")

    # 全チャンク揃ったら書き込み
    if len(buffer[message_id]["chunks"]) == total:
        print(f"→ All chunks received for {filename}. Writing file...")

        save_path = os.path.join(output_dir, filename)

        with open(save_path, "wb") as f:
            for i in range(total):
                f.write(buffer[message_id]["chunks"][i])

        print(f"Saved: {save_path}")

        # 後片付け
        del buffer[message_id]


# ---------------------------------------
# Telemetry JSON の処理
# ---------------------------------------
def handle_telemetry(payload: bytes):
    data = json.loads(payload.decode("utf-8"))
    print("\n--- Telemetry Data ---")
    print(json.dumps(data, indent=2, ensure_ascii=False))


# ---------------------------------------
# MQTT コールバック
# ---------------------------------------
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected!")
        client.subscribe(topic_binary)
        client.subscribe(topic_json)
    else:
        print(f"Failed to connect: rc={rc}")


def on_message(client, userdata, msg):
    if msg.topic == topic_binary:
        handle_binary_chunk(msg.payload)
    elif msg.topic == topic_json:
        handle_telemetry(msg.payload)


# ---------------------------------------
# Main
# ---------------------------------------
def main():
    client = mqtt.Client(
        client_id="python_binary_receiver",
        callback_api_version=mqtt.CallbackAPIVersion.VERSION1
    )

    client.on_connect = on_connect
    client.on_message = on_message

    print("Connecting to MQTT broker...")
    client.connect(broker_address, port, 60)
    client.loop_forever()


if __name__ == "__main__":
    main()
