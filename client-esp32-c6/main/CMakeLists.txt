idf_component_register(
    SRCS "main.c" "irrigation_model.c" 
    INCLUDE_DIRS "."
    REQUIRES 
        esp_http_client    # ← AJOUTEZ CETTE LIGNE
        esp_wifi 
        nvs_flash
)