import { useState } from "react";
import { StatusBar } from "expo-status-bar";
import {
  ActivityIndicator,
  Button,
  Image,
  Linking,
  SafeAreaView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import * as ImagePicker from "expo-image-picker";

import { predictImage } from "./api";
import { CONFIDENCE_THRESHOLD } from "./config";

export default function App() {
  const [imageUri, setImageUri] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [permissionDenied, setPermissionDenied] = useState(false);

  async function takePhoto() {
    setError(null);
    setResult(null);

    // 1. Spørg om lov til kameraet
    const permission = await ImagePicker.requestCameraPermissionsAsync();
    if (!permission.granted) {
      setPermissionDenied(true);
      return;
    }
    setPermissionDenied(false);

    // 2. Åbn kameraet
    const photo = await ImagePicker.launchCameraAsync({
      quality: 0.7, // mindre fil = hurtigere upload
      allowsEditing: false,
    });
    if (photo.canceled) return; // brugeren trykkede tilbage

    const uri = photo.assets[0].uri;
    setImageUri(uri);

    // 3. Send til backend
    setLoading(true);
    try {
      const prediction = await predictImage(uri);
      setResult(prediction);
    } catch (e) {
      setError(e.message ?? "Noget gik galt. Prøv igen.");
    } finally {
      setLoading(false);
    }
  }

  const isConfident = result !== null && result.sikkerhed >= CONFIDENCE_THRESHOLD;
  const percent = result ? (result.sikkerhed * 100).toFixed(0) : null;

  return (
    <SafeAreaView style={styles.container}>
      <Text style={styles.title}>Affaldssortering</Text>

      {permissionDenied && (
        <View style={styles.box}>
          <Text style={styles.errorText}>
            Kameraet er nødvendigt for at bruge denne funktion. Giv appen adgang i indstillinger.
          </Text>
          <Button title="Åbn indstillinger" onPress={() => Linking.openSettings()} />
        </View>
      )}

      {imageUri && <Image source={{ uri: imageUri }} style={styles.image} />}

      {loading && (
        <View style={styles.box}>
          <ActivityIndicator size="large" />
          <Text>Analyserer billedet...</Text>
        </View>
      )}

      {error && (
        <View style={styles.box}>
          <Text style={styles.errorText}>{error}</Text>
        </View>
      )}

      {result && !loading && (
        <View style={styles.box}>
          {isConfident ? (
            <>
              <Text style={styles.resultCategory}>{result.fraktion}</Text>
              <Text>Sikkerhed: {percent} %</Text>
            </>
          ) : (
            <Text style={styles.errorText}>
              Modellen er usikker ({percent} %). Tag venligst et nyt billede, gerne tættere på og
              med bedre lys.
            </Text>
          )}
        </View>
      )}

      <Button title="Tag billede" onPress={takePhoto} disabled={loading} />
      <StatusBar style="auto" />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#fff",
    alignItems: "center",
    justifyContent: "center",
    padding: 16,
    gap: 16,
  },
  title: { fontSize: 24, fontWeight: "bold" },
  image: { width: 260, height: 260, borderRadius: 12 },
  box: { alignItems: "center", gap: 8 },
  errorText: { color: "#b00020", textAlign: "center" },
  resultCategory: { fontSize: 28, fontWeight: "bold" },
});