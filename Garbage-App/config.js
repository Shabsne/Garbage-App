// Indstillinger der er nemme at ændre ét sted.

// Computerens IP på det lokale Wi-Fi, hvor serveren kører (find den med ipconfig / ifconfig).
// Telefonen og computeren SKAL være på samme Wi-Fi.
// "localhost" virker IKKE fra telefonen, fordi localhost så peger på telefonen selv.
export const API_URL = "http://192.168.0.21:8000";

// Endpoint-stien i FastAPI (server/main.py)
export const PREDICT_PATH = "/predict";

// Appen viser kun et svar, hvis modellen er mindst så sikker (0.7 = 70 %)
export const CONFIDENCE_THRESHOLD = 0.7;

// Hvor længe vi venter på serveren, før vi giver op (millisekunder)
export const REQUEST_TIMEOUT_MS = 15000;