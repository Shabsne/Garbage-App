from fastapi import FastAPI, UploadFile, File
from PIL import Image, ImageOps
import torch
from torch import nn
from torchvision import models, transforms
import io

KLASSER = [
    "battery", "biological", "brown-glass", "cardboard",
    "clothes", "green-glass", "metal", "paper",
    "plastic", "shoes", "trash", "white-glass",
]

model = models.resnet18()
model.fc = nn.Linear(model.fc.in_features, len(KLASSER))
model.load_state_dict(torch.load("resnet.pt", map_location="cpu"))
model.eval()

tf = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

GRÆNSE = 0.7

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
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(indhold))).convert("RGB")
    with torch.no_grad():
        p = torch.softmax(model(tf(img).unsqueeze(0)), dim=1)[0]
    i = int(p.argmax())
    klasse = KLASSER[i]
    sikkerhed = float(p[i])
    return {
        "klasse": klasse,
        "fraktion": FRAKTION[klasse],
        "sikkerhed": round(sikkerhed, 2),
        "sikker": sikkerhed >= GRÆNSE,
    }