from ultralytics import YOLO

model = YOLO("yolo11n-cls.pt")
model.train(data="affald", epochs=100, patience=10, imgsz=224, device="mps")
model.val(data="affald", split="test", device="mps")