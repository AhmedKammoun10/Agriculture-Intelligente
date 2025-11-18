#ifndef IRRIGATION_MODEL_H
#define IRRIGATION_MODEL_H

#include <math.h>

// Paramètres de normalisation
extern const float SCALER_MEAN[4];
extern const float SCALER_SCALE[4];

// Poids du modèle MLP
extern const float WEIGHTS1[4][8];
extern const float BIAS1[8];
extern const float WEIGHTS2[8][4];
extern const float BIAS2[4];
extern const float WEIGHTS3[4];
extern const float BIAS3;

// Variable globale pour la probabilité
extern float current_probability;

// Fonction d'activation ReLU
static inline float relu(float x) {
    return (x > 0.0f) ? x : 0.0f;
}

// Fonction de prédiction principale
int predict_irrigation(float soil_moisture, float temperature, 
                      float air_humidity, float solar_radiation);

#endif // IRRIGATION_MODEL_H