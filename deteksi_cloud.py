from inference_sdk import InferenceHTTPClient

# 1. Menghubungkan ke server dg API 
CLIENT = InferenceHTTPClient(
    api_url="https://classify.roboflow.com",
    api_key="96NNJLKQiTV0fzb6JeEk" 
)

# 2. Path file foto sampah yang ingin ditebak
image_file = "train/Plastics/pet-3-_jpg.rf.4dc25cc64a2c790f4f47e6ad4be7fb16.jpg"

# 3. Mengirim foto ke model klasifikasi Roboflow
# model yg dipakai di roboflow
result = CLIENT.infer(
    image_file, 
    model_id="waste-classification-awlni-o55f1/3"
)

# 4. Menampilkan hasil tebakannya
print("--- Hasil Prediksi AI  ---")
print(result)