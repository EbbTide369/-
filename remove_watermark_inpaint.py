import cv2
import numpy as np
import subprocess
from pathlib import Path


src = Path("/Users/ebbtide/Downloads/01e96e65640c36504f0370019bd73e13b8_258.mp4")
silent = Path("/Users/ebbtide/Documents/New project 2/reference-no-watermark-inpaint-silent.mp4")
out = Path("/Users/ebbtide/Documents/New project 2/reference-no-watermark-inpaint.mp4")

cap = cv2.VideoCapture(str(src))
fps = cap.get(cv2.CAP_PROP_FPS)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
writer = cv2.VideoWriter(str(silent), fourcc, fps, (width, height))

# Watermark is centered; keep the ROI tight so the red fan and border stay untouched.
x1, y1, x2, y2 = 505, 305, 780, 420
kernel = np.ones((3, 3), np.uint8)

while True:
    ok, frame = cap.read()
    if not ok:
        break

    roi = frame[y1:y2, x1:x2]
    b, g, r = cv2.split(roi)

    # The watermark is gray/white. Even when it crosses the red fan, it lifts
    # blue and green channels much more than the fan itself does.
    neutral_text = (b > 42) & (g > 42) & (r > 62) & (np.abs(b.astype(np.int16) - g.astype(np.int16)) < 42)
    bright_text = (b > 70) & (g > 70) & (r > 92)
    mask = (neutral_text | bright_text).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.dilate(mask, kernel, iterations=1)

    repaired = cv2.inpaint(roi, mask, 3, cv2.INPAINT_TELEA)
    frame[y1:y2, x1:x2] = repaired
    writer.write(frame)

cap.release()
writer.release()

subprocess.run(
    [
        "ffmpeg",
        "-y",
        "-i",
        str(silent),
        "-i",
        str(src),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-c:a",
        "copy",
        "-shortest",
        str(out),
    ],
    check=True,
)
