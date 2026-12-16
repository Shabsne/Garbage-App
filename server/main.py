from fastapi import FastAPI, UploadFile, File
from ultralytics import YOLO
from PIL import Image, ImageOps
from rembg import remove, new_session
import io

model = YOLO("model.pt")
session = new_session()
FJERN_BAGGRUND = True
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


def hvid_baggrund(img):
    uden = remove(img, session=session)
    hvid = Image.new("RGB", uden.size, (255, 255, 255))
    hvid.paste(uden, mask=uden.split()[3])
    return hvid


@app.get("/")
def root():
    return {"besked": "Serveren kører"}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    indhold = await file.read()
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(indhold))).convert("RGB")
    if FJERN_BAGGRUND:
        img = hvid_baggrund(img)
    img.save("sidste_billede.png")
    r = model(img, verbose=False)[0]
    klasse = r.names[r.probs.top1]
    sikkerhed = float(r.probs.top1conf)
    return {
        "klasse": klasse,
        "fraktion": FRAKTION[klasse],
        "sikkerhed": round(sikkerhed, 2),
        "sikker": sikkerhed >= GRÆNSE,
    }