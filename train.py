# from ultralytics import YOLO
# import onnx
# model = YOLO('yolov8n.yaml')
# model = YOLO('yolov8n.pt')
# path = '/content/datasets/waste-detection-9/data.yaml'
# results = model.train(data=path, epochs=50)
# results = model.val()
# success = model.export(format='onnx')

from ultralytics import YOLO
import cv2

# ───────────────── LOAD YOLO MODEL ─────────────────

# COCO pretrained model
# Detects phone, laptop, bottle, chair, person etc.

model = YOLO("yolov8n.pt")

# ───────────────── START CAMERA ─────────────────

cap = cv2.VideoCapture(0)

# Change camera index if needed
# cap = cv2.VideoCapture(1)

while True:

    ret, frame = cap.read()

    if not ret:
        print("Camera not working")
        break

    # ───────────────── DETECTION ─────────────────

    results = model(frame)

    # Draw boxes + labels
    annotated_frame = results[0].plot()

    # ───────────────── SHOW CAMERA ─────────────────

    cv2.imshow("Smart AI Detection", annotated_frame)

    # ───────────────── PRINT DETECTIONS ─────────────────

    boxes = results[0].boxes

    if boxes is not None:

        for box in boxes:

            cls_id = int(box.cls[0])

            conf = float(box.conf[0])

            label = model.names[cls_id]

            print(f"{label} ({conf:.2f})")

    # ───────────────── EXIT ─────────────────

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# ───────────────── RELEASE CAMERA ─────────────────

cap.release()

cv2.destroyAllWindows()