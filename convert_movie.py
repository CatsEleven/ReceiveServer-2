import cv2
import os
import glob

def images_to_video(
    input_dir="received_images",
    output_dir="movies",
    base_name="output",
    fps=2
):
    """
    received_images 内の PNG を順番に読み込み、
    movies/output_X.mp4 として保存する。
    """

    # 入力画像の取得（1.png, 2.png ... の自然順）
    image_paths = sorted(
        glob.glob(os.path.join(input_dir, "*.png")),
        key=lambda x: int(os.path.splitext(os.path.basename(x))[0])
    )

    if len(image_paths) == 0:
        raise FileNotFoundError("動画にする PNG 画像が見つかりません")

    # 出力フォルダ作成
    os.makedirs(output_dir, exist_ok=True)

    # 連番ファイル名の生成
    idx = 1
    while True:
        output_path = os.path.join(output_dir, f"{base_name}_{idx}.mp4")
        if not os.path.exists(output_path):
            break
        idx += 1

    # 1枚目で画像サイズ取得
    first = cv2.imread(image_paths[0])
    height, width, _ = first.shape

    # 動画ライター設定
    fourcc = cv2.VideoWriter_fourcc(*'H264')
    video = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    # フレーム追加
    for path in image_paths:
        frame = cv2.imread(path)
        if frame is None:
            print(f"読み込み失敗: {path}")
            continue
        video.write(frame)
        print(f"Added frame: {path}")

    video.release()
    print(f"動画保存完了: {output_path}")

images_to_video()
