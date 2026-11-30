from fastapi import FastAPI, UploadFile, File

app = FastAPI()

@app.get("/")
def root():
    return {"besked": "Serveren kører"}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    indhold = await file.read()
    return {
        "filnavn": file.filename,
        "størrelse_bytes": len(indhold),
        "fraktion": "plast",
        "sikkerhed": 0.99,
    }