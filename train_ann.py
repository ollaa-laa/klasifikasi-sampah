import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator


IMG_HEIGHT = 128
IMG_WIDTH = 128
BATCH_SIZE = 32

# 2.memproses data
train_datagen = ImageDataGenerator(rescale=1./255)
val_datagen = ImageDataGenerator(rescale=1./255)

print("=== Memuat Dataset Citra Digital ===")

train_generator = train_datagen.flow_from_directory(
    'dataset_final/train',
    target_size=(IMG_HEIGHT, IMG_WIDTH),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    classes=['Organic_Waste','Plastics','Carton','Paper_and_Cardboard','Aluminium']
)

val_generator = val_datagen.flow_from_directory(
    'dataset_final/val',
    target_size=(IMG_HEIGHT, IMG_WIDTH),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    classes=['Organic_Waste','Plastics','Carton','Paper_and_Cardboard','Aluminium']
)
print("\nDataset berhasil dimuat dan program awal ANN udh siap tuk dijalankan.")

#3 membangun arsitektur ann

model = tf.keras.models.Sequential([
    #layer 1 untk ngerubah gambar 2d jd 1d
    tf.keras.layers.Flatten(input_shape=(IMG_HEIGHT, IMG_WIDTH, 3)),

    #layer 2 hidden layer dengan 128 neuron dan fungsi aktivasi ReLU
    tf.keras.layers.Dense(128, activation='relu'),

    #layer 3 hidden layer dengan 64 neuron saraf biar tambah padek
    tf.keras.layers.Dense(64, activation='relu'),

    #layer 4 output layer dengan 5 neuron sesuai jumlah kelas dan fungsi aktivasi softmax
    tf.keras.layers.Dense(5, activation='softmax')
])
#menampilkan ringkasan arsitektur model
print("\n=== Arsitektur ANN  olla programer aamiin===")
model.summary()

#4. kompilasi model

model.compile(optimizer='adam', #driver otomatis yg cari rumus terbaik
                loss='categorical_crossentropy', #rumus buat ngitung brpa banyak error tebakannya
                metrics=['accuracy']) #skor nilai buat ngeliat akurasinya 0.0 - 1.0

#5. latih model dengan data training dan validasi
print("\n=== Melatih Model ANN programer & developer ola aamiin===")

#suruh ann bljr selama 20 putaran (epoch) buat percobaan awal
history = model.fit(
    train_generator,
    validation_data=val_generator,
    epochs=20
)
print("\n=== Pelatihan ANN selesai. Model siap untuk dievaluasi dan digunakan, by Olla bae ===")

