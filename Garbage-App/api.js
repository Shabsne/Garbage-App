import { File } from "expo-file-system";
import { API_URL, PREDICT_PATH, REQUEST_TIMEOUT_MS } from "./config";

// Svar fra serveren (server/main.py), JSON:
// { "klasse": "plastic", "fraktion": "Plast", "sikkerhed": 0.93 }
//   klasse    = modellens præcise klasse (fx "brown-glass")
//   fraktion  = sorteringskategori som brugeren skal se (fx "Glas")
//   sikkerhed = sandsynlighed mellem 0 og 1

// Sender et billede til backend og returnerer { klasse, fraktion, sikkerhed }.
// Kaster en Error med en brugervenlig tekst, hvis noget går galt.
export async function predictImage(imageUri) {
  // Billedet sendes som multipart/form-data, ligesom en filupload i en formular.
  // Feltnavnet "file" skal passe til parameteren i FastAPI: predict(file: UploadFile)
  // Expos fetch kræver en File/Blob. Det gamle { uri, name, type }-objekt giver fejlen
  // "Unsupported FormDataPart implementation".
  const formData = new FormData();
  formData.append("file", new File(imageUri), "photo.jpg");

  // AbortController gør, at vi kan afbryde, hvis serveren ikke svarer.
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  try {
    const response = await fetch(`${API_URL}${PREDICT_PATH}`, {
      method: "POST",
      body: formData,
      signal: controller.signal,
      // Vigtigt: sæt IKKE Content-Type selv. fetch tilføjer den med den rigtige "boundary".
    });

    if (!response.ok) {
      throw new Error(`Serveren svarede med fejl (${response.status}).`);
    }

    const data = await response.json();

    if (
      typeof data.klasse !== "string" ||
      typeof data.fraktion !== "string" ||
      typeof data.sikkerhed !== "number"
    ) {
      throw new Error("Serveren sendte et svar i et uventet format.");
    }

    return { klasse: data.klasse, fraktion: data.fraktion, sikkerhed: data.sikkerhed };
  } catch (err) {
    if (err.name === "AbortError") {
      throw new Error("Serveren svarer ikke. Tjek at den kører, og at du er på samme Wi-Fi.");
    }
    if (err instanceof TypeError) {
      // fetch kaster TypeError ved netværksfejl
      throw new Error("Kunne ikke nå serveren. Tjek Wi-Fi og IP-adressen i config.js.");
    }
    throw err;
  } finally {
    clearTimeout(timer);
  }
}