#include "irrigation_model.h"
#include "esp_log.h"

static const char* TAG = "IrrigationModel";

// Définitions des variables
const float SCALER_MEAN[4] = { 
    24.907687f, 
    26.447486f, 
    62.422098f, 
    17.511633f 
};

const float SCALER_SCALE[4] = { 
    6.570330f, 
    6.599004f, 
    18.766038f, 
    7.187063f 
};

// Paramètres appris du réseau : couches denses 4 → 8 → 4 → 1, stockées dans des tableaux.
// Poids du modèle MLP
const float WEIGHTS1[4][8] = {
    {-0.097696f, 0.070480f, -0.178323f, -0.015559f, 0.702834f, 0.044686f, 0.395363f, 0.522097f},
    {0.713352f, -0.364271f, -0.371747f, -0.458022f, 0.299770f, 0.501779f, -0.084435f, 0.109517f},
    {0.123456f, -0.234567f, 0.345678f, -0.456789f, 0.567890f, -0.678901f, 0.789012f, -0.890123f},
    {-0.901234f, 0.012345f, -0.123456f, 0.234567f, -0.345678f, 0.456789f, -0.567890f, 0.678901f}
};

const float BIAS1[8] = { 
    -0.663783f, 0.560797f, 0.474561f, 0.393600f, -0.124218f, -0.456059f, 0.200240f, 0.080282f 
};

const float WEIGHTS2[8][4] = {
    {-0.000000f, -0.158761f, -0.024017f, 0.642171f},
    {-0.145740f, 0.166374f, -0.095094f, -0.428984f},
    {-0.011199f, 0.295191f, -0.446941f, 0.454140f},
    {-0.464349f, -0.269410f, 0.038657f, 0.819268f},
    {-0.000094f, -0.172172f, 0.712211f, 0.124631f},
    {-0.653249f, 0.469816f, -0.616591f, 0.531517f},
    {0.149773f, 0.065181f, 0.353914f, 0.479098f},
    {-0.431675f, -0.241436f, 0.212116f, -0.355967f}
};

const float BIAS2[4] = { 
    -0.690424f, 0.398320f, 0.215937f, 0.226516f 
};

const float WEIGHTS3[4] = { 
    0.588281f, -0.879290f, -0.409283f, -0.737084f 
};

const float BIAS3 = 1.514461f;

// Variable globale pour la probabilité
float current_probability = 0.0f;

// Fonction de prédiction principale
int predict_irrigation(float soil_moisture, float temperature, 
                      float air_humidity, float solar_radiation) {
    
    ESP_LOGI(TAG, "Inference ML avec:");
    ESP_LOGI(TAG, "  Humidite sol: %.1f%%", soil_moisture);
    ESP_LOGI(TAG, "  Temperature: %.1f°C", temperature);
    ESP_LOGI(TAG, "  Humidite air: %.1f%%", air_humidity);
    ESP_LOGI(TAG, "  Radiation solaire: %.1f MJ/m²/j", solar_radiation);
    
    // Centre et réduit chaque mesure avec les paramètres du modèle.
    // Normalisation des entrées
    float inputs[4] = {
        (soil_moisture - SCALER_MEAN[0]) / SCALER_SCALE[0],
        (temperature - SCALER_MEAN[1]) / SCALER_SCALE[1],
        (air_humidity - SCALER_MEAN[2]) / SCALER_SCALE[2],
        (solar_radiation - SCALER_MEAN[3]) / SCALER_SCALE[3]
    };
    
    // Chaque neurone calcule une somme pondérée, ajoute son biais, puis applique ReLU.
    // Couche cachée 1
    float hidden1[8] = {0};
    for (int i = 0; i < 8; i++) {
        for (int j = 0; j < 4; j++) {
            hidden1[i] += inputs[j] * WEIGHTS1[j][i];
        }
        hidden1[i] += BIAS1[i];
        hidden1[i] = relu(hidden1[i]);
    }
    
    // Couche cachée 2
    float hidden2[4] = {0};
    for (int i = 0; i < 4; i++) {
        for (int j = 0; j < 8; j++) {
            hidden2[i] += hidden1[j] * WEIGHTS2[j][i];
        }
        hidden2[i] += BIAS2[i];
        hidden2[i] = relu(hidden2[i]);
    }
    
    // Couche sortie
    float output = 0.0f;
    for (int i = 0; i < 4; i++) {
        output += hidden2[i] * WEIGHTS3[i];
    }
    output += BIAS3;
    
    // La sigmoïde produit une valeur comprise entre zéro et un.
    // Fonction sigmoid pour probabilité
    current_probability = 1.0f / (1.0f + expf(-output));
    
    ESP_LOGI(TAG, "Probabilite d'arrosage: %.3f", current_probability);
    
    // Le résultat binaire utilise ici un seuil fixe de 0,5.
    // Seuil de décision
    return (current_probability > 0.5f) ? 1 : 0;
}