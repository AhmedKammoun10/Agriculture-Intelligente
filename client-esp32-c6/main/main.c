#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include "esp_log.h"
#include "esp_wifi.h"
#include "esp_event.h"
#include "esp_netif.h"
#include "nvs_flash.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_system.h"
#include "lwip/err.h"
#include "lwip/sockets.h"
#include "lwip/sys.h"
#include "lwip/netdb.h"
#include "irrigation_model.h"

#define WIFI_SSID      "****"
#define WIFI_PASS      "****"
#define SERVER_HOST    "192.0.2.1" // Adresse de documentation : remplacez-la localement.
#define SERVER_PORT    5001

static const char *TAG = "ESP32_Agriculture";

typedef struct {
    float soil_moisture;
    float temperature;
    float air_humidity;
    float solar_radiation;
    int irrigation_decision;
    float probability;
    char timestamp[20];
    char device_id[32];
} sensor_data_t;

static sensor_data_t current_data;

// Fonction de debug pour analyser la décision
void debug_irrigation_decision(float soil_moisture, float temperature, 
                              float air_humidity, float solar_radiation,
                              int decision, float probability) {
    
    ESP_LOGI(TAG, "🔍 DEBUG DÉCISION D'IRRIGATION:");
    ESP_LOGI(TAG, "│   Humidité sol: %.1f%%", soil_moisture);
    ESP_LOGI(TAG, "│   Température:  %.1f°C", temperature);
    ESP_LOGI(TAG, "│   Humidité air: %.1f%%", air_humidity);
    ESP_LOGI(TAG, "│   Radiation:    %.1f MJ/m²/j", solar_radiation);
    ESP_LOGI(TAG, "│   Décision:     %s", decision ? "IRRIGUER" : "ATTENDRE");
    ESP_LOGI(TAG, "│   Probabilité:  %.3f", probability);
    
    // Analyse des seuils (uniquement informatif)
    if (soil_moisture < 40.0f) {
        ESP_LOGI(TAG, "📊 INFO: Humidité sol < 40%% - Condition critique");
    } else if (soil_moisture < 50.0f) {
        ESP_LOGI(TAG, "📊 INFO: Humidité sol 40-50%% - Zone de décision");
    } else {
        ESP_LOGI(TAG, "📊 INFO: Humidité sol > 50%% - Condition favorable");
    }
    
    ESP_LOGI(TAG, "└─────────────────────────────────────────────┘");
}

// Conversion W/m² vers MJ/m²/jour
float convert_to_MJ_per_day(float radiation_W) {
    // 1 W/m² = 0.0864 MJ/m²/jour (sur 24 heures)
    return radiation_W * 0.0864f;
}

// Génération de données simulées avec unités CORRECTES pour le modèle
void generate_agriculture_data(void) {
    static int scenario = 0;
    
    time_t now;
    struct tm timeinfo;
    time(&now);
    localtime_r(&now, &timeinfo);
    
    // Alterner entre deux scénarios pour voir les deux cas
    scenario = (scenario + 1) % 2;
    
    if (scenario == 0) {
        // SCÉNARIO 1: Conditions qui devraient déclencher l'irrigation
        current_data.soil_moisture = 35.0f + (rand() % 100) / 10.0f; // 35-45%
        current_data.temperature = 28.0f + (rand() % 150) / 10.0f;   // 28-43°C
        current_data.air_humidity = 30.0f + (rand() % 300) / 10.0f;  // 30-60%
        
        // Radiation en MJ/m²/jour (plage réaliste : 15-25 MJ/m²/jour)
        float radiation_W = 800.0f + (rand() % 700); // 800-1500 W/m²
        current_data.solar_radiation = convert_to_MJ_per_day(radiation_W);
    } else {
        // SCÉNARIO 2: Conditions qui ne devraient PAS déclencher l'irrigation
        current_data.soil_moisture = 55.0f + (rand() % 250) / 10.0f; // 55-80%
        current_data.temperature = 20.0f + (rand() % 100) / 10.0f;   // 20-30°C
        current_data.air_humidity = 60.0f + (rand() % 400) / 10.0f;  // 60-100%
        
        // Radiation faible en MJ/m²/jour (plage réaliste : 5-10 MJ/m²/jour)
        float radiation_W = 100.0f + (rand() % 400); // 100-500 W/m²
        current_data.solar_radiation = convert_to_MJ_per_day(radiation_W);
    }
    
    // Assurer les limites réalistes
    current_data.soil_moisture = fmaxf(20.0f, fminf(80.0f, current_data.soil_moisture));
    current_data.temperature = fmaxf(15.0f, fminf(45.0f, current_data.temperature));
    current_data.air_humidity = fmaxf(20.0f, fminf(100.0f, current_data.air_humidity));
    current_data.solar_radiation = fmaxf(1.0f, fminf(30.0f, current_data.solar_radiation));
    
    snprintf(current_data.timestamp, sizeof(current_data.timestamp), 
             "%02d:%02d:%02d", timeinfo.tm_hour, timeinfo.tm_min, timeinfo.tm_sec);
    
    strcpy(current_data.device_id, "esp32c6_field_001");
    
    ESP_LOGI(TAG, "🌱 Données générées - Sol: %.1f%%, Temp: %.1f°C, Radiation: %.1f MJ/m²/j", 
             current_data.soil_moisture, current_data.temperature, current_data.solar_radiation);
    
    // Log du scénario actuel
    if (scenario == 0) {
        ESP_LOGI(TAG, "🎯 SCÉNARIO: Conditions favorables à l'irrigation");
    } else {
        ESP_LOGI(TAG, "🎯 SCÉNARIO: Conditions défavorables à l'irrigation");
    }
}

// Gestionnaire d'événements WiFi
static void wifi_event_handler(void* arg, esp_event_base_t event_base,
                               int32_t event_id, void* event_data)
{
    if (event_base == WIFI_EVENT && event_id == WIFI_EVENT_STA_START) {
        esp_wifi_connect();
    } else if (event_base == WIFI_EVENT && event_id == WIFI_EVENT_STA_DISCONNECTED) {
        ESP_LOGI(TAG, "📡 Reconnexion WiFi...");
        vTaskDelay(3000 / portTICK_PERIOD_MS);
        esp_wifi_connect();
    } else if (event_base == IP_EVENT && event_id == IP_EVENT_STA_GOT_IP) {
        ip_event_got_ip_t* event = (ip_event_got_ip_t*) event_data;
        ESP_LOGI(TAG, "✅ WiFi connecté! IP: " IPSTR, IP2STR(&event->ip_info.ip));
    }
}

// Initialisation WiFi
void wifi_init(void)
{
    ESP_LOGI(TAG, "📡 Initialisation WiFi...");
    
    esp_netif_init();
    esp_event_loop_create_default();
    esp_netif_create_default_wifi_sta();

    // Enregistrement des gestionnaires d'événements
    esp_event_handler_instance_t instance_any_id;
    esp_event_handler_instance_t instance_got_ip;
    esp_event_handler_instance_register(WIFI_EVENT,
                                        ESP_EVENT_ANY_ID,
                                        &wifi_event_handler,
                                        NULL,
                                        &instance_any_id);
    esp_event_handler_instance_register(IP_EVENT,
                                        IP_EVENT_STA_GOT_IP,
                                        &wifi_event_handler,
                                        NULL,
                                        &instance_got_ip);

    wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
    esp_wifi_init(&cfg);

    wifi_config_t wifi_config = {
        .sta = {
            .ssid = WIFI_SSID,
            .password = WIFI_PASS,
        },
    };

    esp_wifi_set_mode(WIFI_MODE_STA);
    esp_wifi_set_config(WIFI_IF_STA, &wifi_config);
    esp_wifi_start();
    
    ESP_LOGI(TAG, "🔄 Connexion WiFi en cours...");
}

// Envoi des données via socket TCP
bool send_agriculture_data_socket(void)
{
    int sock = socket(AF_INET, SOCK_STREAM, IPPROTO_IP);
    if (sock < 0) {
        ESP_LOGE(TAG, "❌ Erreur création socket");
        return false;
    }

    struct sockaddr_in dest_addr;
    dest_addr.sin_addr.s_addr = inet_addr(SERVER_HOST);
    dest_addr.sin_family = AF_INET;
    dest_addr.sin_port = htons(SERVER_PORT);

    // Timeout de connexion
    struct timeval timeout;
    timeout.tv_sec = 5;
    timeout.tv_usec = 0;
    setsockopt(sock, SOL_SOCKET, SO_SNDTIMEO, &timeout, sizeof(timeout));

    ESP_LOGI(TAG, "🔗 Connexion à %s:%d", SERVER_HOST, SERVER_PORT);
    int err = connect(sock, (struct sockaddr *)&dest_addr, sizeof(dest_addr));
    if (err != 0) {
        ESP_LOGE(TAG, "❌ Erreur connexion socket: %d", errno);
        close(sock);
        return false;
    }

    // Préparer les données JSON
    char json_data[512];
    int json_len = snprintf(json_data, sizeof(json_data),
        "{\"soil_moisture\":%.1f,\"temperature\":%.1f,\"air_humidity\":%.1f,"
        "\"solar_radiation\":%.1f,\"irrigation_decision\":%d,\"probability\":%.3f,"
        "\"timestamp\":\"%s\",\"device_id\":\"%s\"}",
        current_data.soil_moisture,
        current_data.temperature,
        current_data.air_humidity,
        current_data.solar_radiation,
        current_data.irrigation_decision,
        current_data.probability,
        current_data.timestamp,
        current_data.device_id
    );

    // Préparer requête HTTP
    char http_request[1024];
    int http_len = snprintf(http_request, sizeof(http_request),
        "POST /api/irrigation HTTP/1.1\r\n"
        "Host: %s:%d\r\n"
        "Content-Type: application/json\r\n"
        "Content-Length: %d\r\n"
        "Connection: close\r\n"
        "\r\n"
        "%s",
        SERVER_HOST, SERVER_PORT, json_len, json_data
    );

    // Envoyer la requête
    int written = send(sock, http_request, http_len, 0);
    if (written < 0) {
        ESP_LOGE(TAG, "❌ Erreur envoi: %d", errno);
        close(sock);
        return false;
    }

    ESP_LOGI(TAG, "✅ Données envoyées (%d bytes)", written);

    // Lire la réponse
    char response[256];
    int read_len = recv(sock, response, sizeof(response)-1, 0);
    if (read_len > 0) {
        response[read_len] = '\0';
        if (strstr(response, "200")) {
            ESP_LOGI(TAG, "📨 Réponse: SUCCÈS");
        }
    }

    close(sock);
    return true;
}

// Affichage local des résultats
void display_agriculture_results(void) {
    ESP_LOGI(TAG, "┌─────────────────────────────────────────────┐");
    ESP_LOGI(TAG, "│        SYSTÈME AGRICOLE INTELLIGENT        │");
    ESP_LOGI(TAG, "├─────────────────────────────────────────────┤");
    ESP_LOGI(TAG, "│ 📊 Données capteurs:");
    ESP_LOGI(TAG, "│   • Humidité sol:    %.1f%%", current_data.soil_moisture);
    ESP_LOGI(TAG, "│   • Température:     %.1f°C", current_data.temperature);
    ESP_LOGI(TAG, "│   • Humidité air:    %.1f%%", current_data.air_humidity);
    ESP_LOGI(TAG, "│   • Radiation sol:   %.1f MJ/m²/j", current_data.solar_radiation);
    ESP_LOGI(TAG, "│   • Horodatage:      %s", current_data.timestamp);
    ESP_LOGI(TAG, "├─────────────────────────────────────────────┤");
    
    if (current_data.irrigation_decision) {
        ESP_LOGI(TAG, "│ 🎯 DÉCISION: ✅ IRRIGATION REQUISE");
        ESP_LOGI(TAG, "│ 📈 Probabilité: %.3f", current_data.probability);
        ESP_LOGI(TAG, "│ 💧 Action: Activation du système");
    } else {
        ESP_LOGI(TAG, "│ 🎯 DÉCISION: ⏸️  IRRIGATION NON REQUISE");
        ESP_LOGI(TAG, "│ 📈 Probabilité: %.3f", current_data.probability);
        ESP_LOGI(TAG, "│ 💧 Action: Système en attente");
    }
    
    ESP_LOGI(TAG, "├─────────────────────────────────────────────┤");
    ESP_LOGI(TAG, "│ 📡 Statut: Envoi données au serveur");
    ESP_LOGI(TAG, "│ 💾 Mémoire: %lu bytes libres", (unsigned long)esp_get_free_heap_size());
    ESP_LOGI(TAG, "└─────────────────────────────────────────────┘");
}

// Tâche principale de gestion agricole
void agriculture_management_task(void *pvParameters) {
    ESP_LOGI(TAG, "🚀 Démarrage du système agricole intelligent");
    
    srand((unsigned int)time(NULL));
    
    int cycle_count = 0;
    
    // Attendre la connexion WiFi
    ESP_LOGI(TAG, "⏳ Attente connexion WiFi...");
    vTaskDelay(10000 / portTICK_PERIOD_MS);
    
    while (1) {
        cycle_count++;
        ESP_LOGI(TAG, "\n🌾 CYCLE AGRICOLE N°%d", cycle_count);
        
        // Générer données agricoles
        generate_agriculture_data();
        
        // DEBUG: Afficher les données avant la prédiction
        ESP_LOGI(TAG, "📊 DONNÉES AVANT PRÉDICTION:");
        ESP_LOGI(TAG, "│   Sol: %.1f%%, Temp: %.1f°C, Air: %.1f%%, Radiation: %.1f MJ/m²/j",
                 current_data.soil_moisture, current_data.temperature,
                 current_data.air_humidity, current_data.solar_radiation);
        
        // Prédiction ML pour l'irrigation (décision par le modèle)
        current_data.irrigation_decision = predict_irrigation(
            current_data.soil_moisture,
            current_data.temperature,
            current_data.air_humidity,
            current_data.solar_radiation
        );
        current_data.probability = current_probability;
        
        // DEBUG: Analyser la décision du modèle
        debug_irrigation_decision(
            current_data.soil_moisture,
            current_data.temperature,
            current_data.air_humidity,
            current_data.solar_radiation,
            current_data.irrigation_decision,
            current_data.probability
        );
        
        // Affichage local
        display_agriculture_results();
        
        // Envoi au serveur web
        ESP_LOGI(TAG, "🌐 Envoi des données au serveur...");
        bool success = send_agriculture_data_socket();
        
        if (success) {
            ESP_LOGI(TAG, "✅ Données envoyées avec succès!");
        } else {
            ESP_LOGE(TAG, "❌ Échec envoi des données");
        }
        
        // Simulation action irrigation
        if (current_data.irrigation_decision) {
            ESP_LOGI(TAG, "🔧 ACTIVATION: Pompe d'eau pour 5 secondes");
        }
        
        ESP_LOGI(TAG, "⏰ Prochain cycle dans 30 secondes...");
        vTaskDelay(30000 / portTICK_PERIOD_MS);
    }
}

void app_main(void) {
    ESP_LOGI(TAG, "🌱 SYSTÈME ESP32-C6 - AGRICULTURE INTELLIGENTE");
    ESP_LOGI(TAG, "🎯 Cible: %s:%d", SERVER_HOST, SERVER_PORT);
    
    // Initialisation NVS
    esp_err_t ret = nvs_flash_init();
    if (ret == ESP_ERR_NVS_NO_FREE_PAGES || ret == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_ERROR_CHECK(nvs_flash_erase());
        ret = nvs_flash_init();
    }
    ESP_ERROR_CHECK(ret);
    
    // Initialisation WiFi
    wifi_init();
    
    // Démarrer la tâche principale
    vTaskDelay(5000 / portTICK_PERIOD_MS);
    xTaskCreate(agriculture_management_task, "agriculture_client", 12288, NULL, 5, NULL);
    
    ESP_LOGI(TAG, "✅ Système agricole initialisé!");
}
