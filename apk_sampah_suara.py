import os
import time
import base64
import requests
import cv2
import pyttsx3
import streamlit as st

#konfigurasi global api
ROBOFLOW_API_KEY = "96NNJLKQiTV0fzb6JeEk"
ROBOFLOW_MODEL_ID = "waste-classification-awlni-o55f1/3"
ROBOFLOW_API_URL = f"https://classify.roboflow.com/{ROBOFLOW_MODEL_ID}?api_key={ROBOFLOW_API_KEY}"

# tampilan awal masuk/halaman
st.set_page_config(
    page_title="ollaSort AI | klasifikasi Sampah",
    layout="wide",
    initial_sidebar_state="collapsed"
)

#load custom css
try:
    with open("style.css") as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
except FileNotFoundError:
    pass

# memuat Icons menggunakan phosphor icons
st.markdown('<link rel="stylesheet" type="text/css" href="https://unpkg.com/@phosphor-icons/web@2.1.1/src/regular/style.css" />', unsafe_allow_html=True)


def get_label_indonesia(label_inggris):
    mapping = {
        "Plastic": "Plastik",
        "Organic Waste": "Sampah Organik",
        "Aluminium": "Aluminium",
        "Paper and Cardboard": "Kertas dan Kardus",
        "Carton": "Karton"
    }
    return mapping.get(label_inggris, label_inggris)

def get_kategori_info(label_inggris):
    return "Organik" if label_inggris == "Organic Waste" else "Anorganik"

def get_rekomendasi(label_inggris):

    return (
"Buang ke tempat sampah organik." if label_inggris == "Organic Waste" 
            else "Buang ke tempat sampah anorganik agar di daur ulang"    
    )
def get_edukasi_info(label_inggris):
    edukasi = {
        "Plastic": "Plastik membutuhkan waktu sangat lama untuk terurai. Memilah plastik sejak awal membantu proses daur ulang dan mengurangi pencemaran lingkungan.",
        "Organic Waste": "Sampah organik dapat diolah menjadi kompos sehingga mengurangi volume sampah yang dibuang ke TPA.",
        "Aluminium": "Aluminium dapat didaur ulang berkali-kali tanpa kehilangan kualitas materialnya.",
        "Paper and Cardboard": "Kertas dan kardus yang dipilah dengan baik dapat diproses kembali menjadi produk baru.",
        "Carton": "Karton yang bersih lebih mudah diproses dalam sistem daur ulang."
    }
    return edukasi.get(label_inggris, "Mengenali jenis sampah sebelum membuangnya membantu proses daur ulang menjadi lebih efektif.<br>Mari bersama menjaga lingkungan dengan memilah sampah dengan benar")

def get_pesan_suara(label_indo, kategori, dikenali=True):
    if not dikenali:
        return "Objek tidak dapat dikenali. Pastikan sampah berada di dalam area pemindaian dan pencahayaan cukup."
    
    if kategori == "Organik":
        return f"Objek berhasil dikenali. Jenis sampah {label_indo}. Sampah ini dapat diolah menjadi kompos."
    else:
        return f"Objek berhasil dikenali. Jenis sampah {label_indo}. Termasuk kategori anorganik. Silakan buang ke tempat sampah anorganik."

#bagiann nan UI 

# Navbar
st.markdown("""
<div class="glass-nav" id="home">
    <div class="nav-logo">
        <i class="ph ph-leaf" style="color: var(--accent);"></i> ollaSort AI
    </div>
    <div class="nav-links">
        <a href="#home">Home</a>
        <a href="#tentang">Teknologi</a>
        <a href="#deteksi">Area Deteksi</a>
    </div>
    <a href="#deteksi" class="nav-btn"><i class="ph ph-scan"></i> Mulai Deteksi</a>
</div>
""", unsafe_allow_html=True)

# Hero Section
st.markdown("""
<div class="hero-section">
    <div class="ai-shape"></div>
    <div class="hero-badge"><i class="ph ph-sparkle"></i> AI Powered Waste Classification</div>
    <h1>Perancangan Sistem klasifikasi Sampah Organik dan Anorganik<br><span class="text-gradient-green">Berbasis Web Menggunakan Metode Artificial Neural Network</span></h1>
    <p class="subtitle" style="margin-bottom: 40px; font-size: 1.15rem;">ollaSort AI adalah aplikasi sistem berbasis web yang mengintegrasikan Computer Vision dan Jaringan Saraf Tiruan (ANN) untuk mendeteksi serta mengklasifikasikan jenis sampah secara instan melalui citra digital. Masa depan Green Technology dimulai dari genggaman Anda.</p>
    <div class="hero-buttons" style="display: flex; gap: 16px; justify-content: center;">
        <a href="#deteksi" class="btn-primary-custom"><i class="ph ph-camera"></i> Mulai Klasifikasi</a>
        <a href="#tentang" class="btn-secondary-custom"><i class="ph ph-brain"></i> Cara Kerja</a>
    </div>
</div>
""", unsafe_allow_html=True)

# tentang Section samo dampa
st.markdown("""
<div id="tentang" style="max-width: 1100px; margin: 120px auto 80px auto; display: flex; flex-wrap: wrap; gap: 60px; align-items: center; padding: 20px;">
    <div style="flex: 1; min-width: 300px;">
        <div style="display: inline-flex; align-items: center; gap: 8px; color: var(--accent); font-weight: 500; margin-bottom: 16px; font-size: 0.85rem; letter-spacing: 0.05em;"><i class="ph ph-cpu"></i> CORE TECHNOLOGY</div>
        <h2 style="font-size: 2.25rem; line-height: 1.2;">Membangun Masa Depan<br><span class="text-gradient-green">Green Technology</span></h2>
        <p style="font-size: 1.05rem;">Pencampuran sampah merupakan hammbatan utama daur ulang global. ollaSort memanfaatkan <strong style="color: var(--text-main); font-weight: 600;">Artificial Neural Network</strong> untuk memberikan solusi visual instan.</p>
        <ul style="color: var(--text-muted); line-height: 2; list-style-type: none; padding-left: 0; margin-top: 32px;">
            <li style="display: flex; align-items: center; gap: 16px; margin-bottom: 16px;"><i class="ph ph-check-circle" style="color: var(--accent); font-size: 1.25rem;"></i><span style="font-size: 0.95rem;">Presisi tinggi melalui arsitektur ANN modern.</span></li>
            <li style="display: flex; align-items: center; gap: 16px; margin-bottom: 16px;"><i class="ph ph-check-circle" style="color: var(--accent); font-size: 1.25rem;"></i><span style="font-size: 0.95rem;">Pemrosesan gambar lokal dengan inferensi ultra-cepat.</span></li>
            <li style="display: flex; align-items: center; gap: 16px;"><i class="ph ph-check-circle" style="color: var(--accent); font-size: 1.25rem;"></i><span style="font-size: 0.95rem;">Dampak langsung terhadap ekosistem berkelanjutan.</span></li>
        </ul>
    </div>
    <div style="flex: 1; min-width: 300px; position: relative;">
        <!-- Background elements removed for cleaner look -->
        
<div style="text-align: center; width: 100%;">
<img src="https://i.pinimg.com/736x/35/5d/9d/355d9d58f5f0ca15fd7d175516c5dd89.jpg" alt="Performance Stats" style="max-width: 100%; border-radius: 16px; box-shadow: 0 10px 30px rgba(0,0,0,0.5);">
</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ko area deteksi
st.markdown('''
<div id="deteksi" style="padding-top: 80px;">
    <div style="text-align: center;"><div class="hero-badge"><i class="ph ph-scan"></i> Terminal Klasifikasi</div></div>
    <h2 style="text-align: center; margin-bottom: 16px;">Inisialisasi <span class="text-gradient-green">Kamera</span></h2>
    <p style="text-align: center; max-width: 600px; margin: 0 auto 64px auto;">Posisikan objek di dalam kotak pemindai kuning. AI Engine kami akan menguraikan citra, menganalisis struktur, dan memberikan hasil klasifikasi secara komprehensif.</p>
</div>
''', unsafe_allow_html=True)

#logic

@st.cache_resource
def get_tts_engine():
    engine = pyttsx3.init()
    engine.setProperty('rate', 150) #ingat ko suaro
    return engine

tts_engine = get_tts_engine()

if "tombol_diklik" not in st.session_state:
    st.session_state.tombol_diklik = False

def pemicu_klasifikasi():
    st.session_state.tombol_diklik = True

def matikan_aplikasi_total():
    st.success("sistem berhasil dimatikan, kamsahamnidaaa!")
    cap_darurat = cv2.VideoCapture(0)
    cap_darurat.release()
    cv2.destroyAllWindows()
    time.sleep(1) #beri jeda sedetik
    os._exit(0)  # Menghentikan aplikasi Streamlit secara paksa

col1, col2, col3 = st.columns([1, 8, 1])

with col2:
    st.markdown('<div class="streamlit-camera-container">', unsafe_allow_html=True)
    kamera_aktif = st.checkbox("Izinkan Akses Kamera", value=True)
    frame_placeholder = st.empty()
    
    col_btn1, col_btn2 = st.columns([1, 1])
    with col_btn1:
        st.button("Jalankan Pemindaian", use_container_width=True, on_click=pemicu_klasifikasi)
    with col_btn2:
        st.button("Hentikan pemindain", use_container_width=True, on_click=matikan_aplikasi_total, type="secondary")
        
    status_placeholder = st.empty()
    st.markdown('</div>', unsafe_allow_html=True)

if not kamera_aktif:
    st.warning("Pemindai dinonaktifkan. Izinkan akses kamera untuk memulai sistem klasifikasi.")

# Footer
st.markdown("""
<div class="modern-footer">
    <div style="display: flex; justify-content: center; gap: 32px; margin-bottom: 40px; font-size: 28px; color: var(--text-muted);">
        <a href="tidak ada" target="_blank" style="color: inherit; transition: all 0.3s ease;" onmouseover="this.style.color='white'" onmouseout="this.style.color='var(--text-muted)'"><i class="ph ph-github-logo"></i></a>
        <a href="http://linkedin.com/in/lasriviolaa" target="_blank" style="color: inherit; transition: all 0.3s ease;" onmouseover="this.style.color='white'" onmouseout="this.style.color='var(--text-muted)'"><i class="ph ph-linkedin-logo"></i></a>
        <a href="mailto:lasriviola2@gmail.com" style="color: inherit; transition: all 0.3s ease;" onmouseover="this.style.color='white'" onmouseout="this.style.color='var(--text-muted)'"><i class="ph ph-envelope-simple"></i></a>
    </div>
    <div style="width: 60px; height: 4px; background: var(--accent); margin: 0 auto 32px auto; border-radius: 4px;"></div>
    <div style="display: flex; align-items: center; justify-content: center; gap: 8px; margin-bottom: 12px;">
        <i class="ph ph-leaf" style="color: var(--accent); font-size: 1.5rem;"></i>
        <h3 style="margin: 0; font-weight: 800; font-size: 1.5rem;">ollaSort AI</h3>
    </div>
    <p style="font-weight: 500; color: var(--text-muted); font-size: 0.95rem;">&copy; 2026. Designed & Developed by ollalaaa.</p>
    <p style="color: rgba(255,255,255,0.3); font-size: 0.85rem; margin-top: 8px;">Pioneering Green Technology with Artificial Intelligence.</p>
</div>
""", unsafe_allow_html=True)


# 2. Logika untuk kamera dengan roboflowf
if kamera_aktif:
    cap = cv2.VideoCapture(0)

    if st.session_state.tombol_diklik:
            st.session_state.tombol_diklik = False  # Reset tombol setelah diklik
            ret,frame = cap.read()
            if not ret:
                st.error("Kamera gagal diakses.")
                st.stop()

            frame = cv2.flip(frame, 1)
            tinggi, lebar, _ = frame.shape
            x1, y1 = int(lebar/4), int(tinggi/4)
            x2, y2 = int(lebar*3/4), int(tinggi*3/4)
            
            gambar_potong = frame[y1:y2, x1:x2] #ko untok nan kotak ijau ditengah
            
            frame_tampilan = frame.copy()
            cv2.rectangle(frame_tampilan, (x1, y1), (x2, y2), (118, 230, 0), 3)
            frame_rgb = cv2.cvtColor(frame_tampilan, cv2.COLOR_BGR2RGB)
            frame_placeholder.image(frame_rgb, channels="RGB")
            
            status_placeholder.markdown('<div class="loading-state"><i class="ph ph-robot spin-icon"></i>  AI sedang menganalisis objek...</div>', unsafe_allow_html=True)

            # mengonversi gambar potongan ke format Base64 untuk dikirim ke api robolow
            _, img_encoded = cv2.imencode('.jpg', gambar_potong)
            img_base64 = base64.b64encode(img_encoded).decode('utf-8')
            
            try:
                # Mengirim request prediksi ke api roboflow
                response = requests.post(
                    ROBOFLOW_API_URL, 
                    data=img_base64, 
                    headers={"Content-Type": "application/x-www-form-urlencoded"}
                )
                hasil_json = response.json()
                
                if 'error' in hasil_json:
                    status_placeholder.error(f"Gagal memproses: {hasil_json['error']}")
                else:
                    kelas_tertinggi = "Tidak Diketahui"
                    confidence = 0
                    
                    if 'predictions' in hasil_json and isinstance(hasil_json['predictions'], dict):
                        prediksi = hasil_json['predictions']
                        if prediksi: 
                            kelas_tertinggi = max(prediksi, key=lambda x: prediksi[x]['confidence'])
                            confidence = prediksi[kelas_tertinggi]['confidence']
                    
                    elif 'predictions' in hasil_json and isinstance(hasil_json['predictions'], list) and len(hasil_json['predictions']) > 0:
                        objek_tertinggi = max(hasil_json['predictions'], key=lambda x: x['confidence'])
                        kelas_tertinggi = objek_tertinggi['class']
                        confidence = objek_tertinggi['confidence']
                    
                    elif 'top' in hasil_json:
                        kelas_tertinggi = hasil_json['top']

                    
                    
                    if kelas_tertinggi != "Tidak Diketahui":
                        label_indo = get_label_indonesia(kelas_tertinggi)
                        kategori = get_kategori_info(kelas_tertinggi)
                        rekomendasi = get_rekomendasi(kelas_tertinggi)
                        edukasi = get_edukasi_info(kelas_tertinggi)
                        pesan_suara = get_pesan_suara(label_indo, kategori, True)
                        
                        conf_pct = int(confidence * 100) if confidence <= 1 else int(confidence)
                        
                        result_html = f"""
                        <div class="result-card fade-in">
                            <div class="result-header">
                                <i class="ph ph-check-circle" style="color: var(--accent); font-size: 1.5rem;"></i> 
                                <h4>Hasil Klasifikasi</h4>
                            </div>
                            <div class="result-body">
                                <div class="result-row">
                                    <span class="label">Jenis Sampah</span>
                                    <span class="value text-gradient-green" style="font-size: 1.25rem;">{label_indo}</span>
                                </div>
                                <div class="result-row">
                                    <span class="label">Kategori</span>
                                    <span class="badge modern-badge">{kategori}</span>
                                </div>
                                <div class="result-row confidence-section">
                                    <div class="conf-header">
                                        <span class="label">Confidence</span>
                                        <span class="value">{conf_pct}%</span>
                                    </div>
                                    <div class="progress-bar-container">
                                        <div class="progress-bar-fill" style="width: {conf_pct}%;"></div>
                                    </div>
                                </div>
                                <div class="rekomendasi-box">
                                    <h5 class="rekomendasi-title">Rekomendasi</h5>
                                    <p class="rekomendasi-text">{rekomendasi}</p>
                                </div>
                                <div class="education-card" style="margin-top: 8px; box-shadow: none; background: rgba(0,0,0,0.15); border-color: rgba(255,255,255,0.05);">
                                    <div class="edu-header">
                                        <h5> Tahukah Kamu?</h5>
                                    </div>
                                    <p class="edu-text">{edukasi}</p>
                                </div>
                            </div>
                        </div>
                        """
                        status_placeholder.markdown(result_html, unsafe_allow_html=True)
                        tts_engine.say(pesan_suara)
                        tts_engine.runAndWait()
                    else:
                        pesan_suara = get_pesan_suara("", "", False)
                        status_placeholder.markdown(f'<div class="error-card fade-in"><i class="ph ph-warning"></i> {pesan_suara}</div>', unsafe_allow_html=True)
                        tts_engine.say(pesan_suara)
                        tts_engine.runAndWait()
                    
            except Exception as e:
                status_placeholder.error(f"Terjadi kesalahan koneksi server: {e}")

    while cap.isOpened() and kamera_aktif:
        ret,frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        tinggi, lebar, _ = frame.shape
        x1, y1 = int(lebar/4), int(tinggi/4)
        x2, y2 = int(lebar*3/4), int(tinggi*3/4)

        cv2.rectangle(frame, (x1, y1), (x2, y2), (118, 230, 0), 2)
        cv2.putText(frame, "Posisikan Sampah di Kotak Kuning", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (118, 230, 0), 2)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_placeholder.image(frame_rgb, channels="RGB")

    cap.release()