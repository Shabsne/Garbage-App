from fastapi import FastAPI, UploadFile, File
from ultralytics import YOLO
from PIL import Image
import io

model = YOLO("model.pt")

FRAKTION = {
    "battery": "Farligt affald",
    "biological": "Madaffald",
    "brown-glass": "Glas",
    "green-glass": "Glas",
    "white-glass": "Glas",
    "cardboard": "Pap",
    "paper": "Papir",
    "plastic": "Plast",
    "metal": "Metal",
    "clothes": "Tekstilaffald",
    "shoes": "Tekstilaffald",
    "trash": "Restaffald",
}

app = FastAPI()

@app.get("/")
def root():
    return {"besked": "Serveren kører"}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    indhold = await file.read()
    img = Image.open(io.BytesIO(indhold)).convert("RGB")
    r = model(img, verbose=False)[0]
    klasse = r.names[r.probs.top1]
    return {
        "klasse": klasse,
        "fraktion": FRAKTION[klasse],
        "sikkerhed": round(float(r.probs.top1conf), 2),
    }