import streamlit as st
import pandas as pd
import numpy as np
import math

# Konfigurasi halaman
st.set_page_config(
    page_title="Metode MOORA - Pemilihan Jurusan",
    page_icon="🎓",
    layout="wide"
)

# Judul aplikasi
st.title("🎓 Penerapan Metode MOORA untuk Pemilihan Jurusan Kuliah")
st.markdown("""
**Aplikasi Sistem Pendukung Keputusan**  
""")

# Sidebar untuk informasi
with st.sidebar:
    st.header("📋 Informasi Aplikasi")
    st.markdown("""
    ### Metode MOORA
    Metode optimasi multi-kriteria yang dikembangkan oleh Brauers dan Zavadkas (2006).
    
    ### Langkah-langkah:
    1. Input nilai kriteria
    2. Normalisasi matriks
    3. Normalisasi terbobot
    4. Perhitungan nilai preferensi
    5. Perankingan alternatif
    
    ### Kriteria:
    - **Benefit (Maximize)**: Semakin tinggi semakin baik
    - **Cost (Minimize)**: Semakin rendah semakin baik
    """)
    
   

# Tab untuk berbagai fitur
tab1, tab2, tab3, tab4 = st.tabs(["📝 Input Data", "🧮 Perhitungan MOORA", "📊 Hasil & Analisis", "ℹ️ Tentang MOORA"])

with tab1:
    st.header("1. Input Data Alternatif dan Kriteria")
    
    # Input jumlah alternatif dan kriteria
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Alternatif Jurusan")
        num_alternatives = st.number_input("Jumlah Alternatif", min_value=1, max_value=10, value=3, step=1)
        
        alternatives = []
        for i in range(num_alternatives):
            alt_name = st.text_input(f"Nama Alternatif {i+1}", value=f"Jurusan {i+1}", key=f"alt_{i}")
            if alt_name:
                alternatives.append(alt_name)
    
    with col2:
        st.subheader("Kriteria Penilaian")
        num_criteria = st.number_input("Jumlah Kriteria", min_value=1, max_value=10, value=4, step=1)
        
        criteria = []
        weights = []
        types = []
        
        for i in range(num_criteria):
            col_a, col_b, col_c = st.columns([2, 1, 1])
            with col_a:
                crit_name = st.text_input(f"Nama Kriteria {i+1}", value=f"Kriteria {i+1}", key=f"crit_name_{i}")
            with col_b:
                weight = st.number_input(f"Bobot {i+1}", min_value=0.0, max_value=1.0, value=0.25, step=0.05, key=f"weight_{i}", format="%.2f")
            with col_c:
                crit_type = st.selectbox(f"Tipe {i+1}", ["Benefit", "Cost"], key=f"type_{i}")
            
            if crit_name:
                criteria.append(crit_name)
                weights.append(weight)
                types.append(1 if crit_type == "Benefit" else -1)  # 1 untuk benefit, -1 untuk cost
    
    # Validasi bobot
    total_weight = sum(weights)
    if total_weight != 1.0:
        st.warning(f"Total bobot = {total_weight:.2f}. Harus sama dengan 1.0! Silakan sesuaikan.")
    
    st.divider()
    
    # Input nilai alternatif untuk setiap kriteria
    st.subheader("2. Nilai Alternatif untuk Setiap Kriteria")
    st.write("Masukkan nilai untuk setiap alternatif pada setiap kriteria (skala 1-10):")
    
     # TAMPILKAN HEADER DENGAN C1, C2, C3, C4
    if len(criteria) > 0:
        # Buat header dengan label C1, C2, C3, C4
        header_cols = st.columns(num_criteria + 1)
        
        with header_cols[0]:
            st.markdown("**Jurusan**")
        
        for j in range(num_criteria):
            with header_cols[j + 1]:
                # Tampilkan label C1, C2, dst dan nama kriteria
                crit_label = f"**C{j+1}: {criteria[j]}**"
                st.markdown(crit_label)
                
    
    # Buat dataframe untuk input nilai
    data_input = []
    
    for i, alt in enumerate(alternatives):
        cols = st.columns(num_criteria + 1)
        with cols[0]:
            st.write(f"**{alt}**")
        
        row_data = [alt]
        for j in range(num_criteria):
            with cols[j+1]:
                value = st.number_input(
                    f"{criteria[j]}",
                    min_value=1,
                    max_value=10,
                    value=5,
                    key=f"val_{i}_{j}",
                    label_visibility="collapsed"
                )
                row_data.append(value)
        
        data_input.append(row_data)
    
    # Konversi ke dataframe
    columns = ["Alternatif"] + criteria
    df_input = pd.DataFrame(data_input, columns=columns)
    
    st.divider()
    st.subheader("Data Input")
    st.dataframe(df_input, use_container_width=True)
    
    # Tombol untuk melanjutkan ke perhitungan
    if st.button("Lakukan Perhitungan MOORA", type="primary", use_container_width=True):
        st.session_state.df_input = df_input
        st.session_state.criteria = criteria
        st.session_state.weights = weights
        st.session_state.types = types
        st.session_state.alternatives = alternatives
        st.rerun()

with tab2:
    st.header("2. Perhitungan Metode MOORA")
    
    if 'df_input' not in st.session_state:
        st.warning("Silakan input data terlebih dahulu di tab '📝 Input Data'")
        st.stop()
    
    # Ambil data dari session state
    df_input = st.session_state.df_input
    criteria = st.session_state.criteria
    weights = st.session_state.weights
    types = st.session_state.types
    alternatives = st.session_state.alternatives
    
    # Tampilkan data input
    with st.expander("Data Input", expanded=True):
        st.dataframe(df_input, use_container_width=True)
        
        # Tampilkan informasi bobot dan tipe kriteria
        weight_info = pd.DataFrame({
            'Kriteria': criteria,
            'Bobot': weights,
            'Tipe': ['Benefit' if t == 1 else 'Cost' for t in types]
        })
        st.write("**Bobot dan Tipe Kriteria:**")
        st.dataframe(weight_info, use_container_width=True)
    
    st.divider()
    
    # Langkah 1: Matriks Keputusan
    st.subheader("Langkah 1: Matriks Keputusan (X)")
    st.write("Matriks awal yang berisi nilai alternatif untuk setiap kriteria:")
    
    # Ekstrak matriks nilai (tanpa kolom alternatif)
    X = df_input.iloc[:, 1:].values.astype(float)
    df_X = pd.DataFrame(X, index=alternatives, columns=criteria)
    st.dataframe(df_X, use_container_width=True)
    
    # Langkah 2: Normalisasi Matriks
    st.subheader("Langkah 2: Normalisasi Matriks (X*)")
    st.latex(r"x_{ij}^* = \frac{x_{ij}}{\sqrt{\sum_{i=1}^{m} x_{ij}^2}}")
    
    # Hitung normalisasi
    X_normalized = np.zeros_like(X, dtype=float)
    
    for j in range(len(criteria)):
        sum_squares = np.sum(X[:, j] ** 2)
        sqrt_sum = np.sqrt(sum_squares)
        if sqrt_sum == 0:
            sqrt_sum = 1  # Hindari pembagian dengan nol
        X_normalized[:, j] = X[:, j] / sqrt_sum
    
    df_X_normalized = pd.DataFrame(X_normalized, index=alternatives, columns=criteria)
    st.dataframe(df_X_normalized.round(4), use_container_width=True)
    
    # Tampilkan perhitungan detail
    with st.expander("Detail Perhitungan Normalisasi"):
        for j, crit in enumerate(criteria):
            st.write(f"**{crit}:**")
            st.write(f"∑x² = {np.sum(X[:, j] ** 2):.4f}")
            st.write(f"√∑x² = {np.sqrt(np.sum(X[:, j] ** 2)):.4f}")
            st.write("---")
    
    # Langkah 3: Normalisasi Terbobot
    st.subheader("Langkah 3: Normalisasi Terbobot (Y)")
    st.latex(r"y_{ij} = w_j \cdot x_{ij}^*")
    
    # Hitung normalisasi terbobot
    Y = X_normalized * weights
    
    df_Y = pd.DataFrame(Y, index=alternatives, columns=criteria)
    st.dataframe(df_Y.round(4), use_container_width=True)
    
    # Langkah 4: Perhitungan Nilai Preferensi
    st.subheader("Langkah 4: Nilai Preferensi (y*)")
    st.latex(r"y_i^* = \sum_{j \in benefit} y_{ij} - \sum_{j \in cost} y_{ij}")
    
    # Hitung nilai preferensi
    preference_scores = []
    
    for i in range(len(alternatives)):
        benefit_sum = 0
        cost_sum = 0
        
        for j in range(len(criteria)):
            if types[j] == 1:  # Benefit
                benefit_sum += Y[i, j]
            else:  # Cost
                cost_sum += Y[i, j]
        
        preference_score = benefit_sum - cost_sum
        preference_scores.append(preference_score)
    
    df_preference = pd.DataFrame({
        'Alternatif': alternatives,
        'Nilai Preferensi': preference_scores
    })
    
    # Urutkan berdasarkan nilai preferensi tertinggi
    df_preference = df_preference.sort_values('Nilai Preferensi', ascending=False)
    df_preference['Peringkat'] = range(1, len(df_preference) + 1)
    
    st.dataframe(df_preference.round(4), use_container_width=True)
    
    # Simpan hasil di session state
    st.session_state.df_preference = df_preference
    st.session_state.X_normalized = X_normalized
    st.session_state.Y = Y
    
    # Debug section untuk validasi
    st.divider()
    st.subheader("🔍 Debug & Validasi")
    
    # Tampilkan nilai dengan presisi lebih tinggi
    st.write("**Nilai Preferensi (presisi tinggi):**")
    df_preference_high_precision = df_preference.copy()
    df_preference_high_precision['Nilai Preferensi'] = df_preference_high_precision['Nilai Preferensi'].apply(lambda x: f"{x:.6f}")
    st.dataframe(df_preference_high_precision, use_container_width=True)
    
    # Cek apakah ada nilai yang sama
    if len(df_preference['Nilai Preferensi'].unique()) < len(df_preference):
        st.warning("⚠️ PERINGATAN: Ada nilai preferensi yang sama persis!")
        st.write("Ini mungkin karena:")
        st.write("1. Input nilai yang identik untuk beberapa alternatif")
        st.write("2. Kesalahan dalam perhitungan")
        st.write("3. Pembulatan yang terlalu agresif")

with tab3:
    st.header("3. Hasil dan Analisis")
    
    if 'df_preference' not in st.session_state:
        st.warning("Silakan lakukan perhitungan terlebih dahulu di tab '🧮 Perhitungan MOORA'")
        st.stop()
    
    df_preference = st.session_state.df_preference
    
    # Tampilkan peringkat
    st.subheader("📈 Hasil Peringkat Jurusan")
    
    # Buat visualisasi peringkat
    col1, col2 = st.columns([2, 1])
    
    with col1:
        try:
            import plotly.express as px
            
            # Urutkan untuk visualisasi
            df_plot = df_preference.sort_values('Nilai Preferensi', ascending=True)
            
            fig = px.bar(
                df_plot,
                x='Nilai Preferensi',
                y='Alternatif',
                orientation='h',
                color='Nilai Preferensi',
                color_continuous_scale='Viridis',
                title='Nilai Preferensi Jurusan'
            )
            fig.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
        except ImportError:
            st.warning("Plotly tidak terinstall. Gunakan: `pip install plotly`")
            # Fallback ke matplotlib
            import matplotlib.pyplot as plt
            
            fig, ax = plt.subplots()
            df_plot = df_preference.sort_values('Nilai Preferensi', ascending=True)
            ax.barh(df_plot['Alternatif'], df_plot['Nilai Preferensi'])
            ax.set_xlabel('Nilai Preferensi')
            ax.set_title('Nilai Preferensi Jurusan')
            st.pyplot(fig)
    
    with col2:
        st.subheader("🏆 Peringkat")
        for idx, row in df_preference.iterrows():
            color = "🟢" if row['Peringkat'] == 1 else "🟡" if row['Peringkat'] == 2 else "🔴"
            st.markdown(f"{color} **{row['Peringkat']}. {row['Alternatif']}**")
            st.markdown(f"`Nilai: {row['Nilai Preferensi']:.4f}`")
            st.markdown("---")
    
    # Analisis hasil
    st.subheader("📋 Analisis Hasil")
    
    # Jurusan terbaik
    best_alternative = df_preference.iloc[0]
    st.success(f"**Jurusan Terbaik: {best_alternative['Alternatif']}** dengan nilai preferensi {best_alternative['Nilai Preferensi']:.4f}")
    
    # Interpretasi hasil
    st.write("**Interpretasi:**")
    st.write("""
    - Nilai preferensi positif menunjukkan bahwa benefit melebihi cost
    - Nilai yang lebih tinggi menunjukkan alternatif yang lebih baik
    - Urutan peringkat menunjukkan prioritas rekomendasi
    """)
    
    # Tampilkan matriks perbandingan
    with st.expander("📊 Matriks Perbandingan Detail"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.write("**Matriks Normalisasi (X*)**")
            df_X_normalized_display = pd.DataFrame(
                st.session_state.X_normalized, 
                index=alternatives, 
                columns=criteria
            ).round(4)
            st.dataframe(df_X_normalized_display, use_container_width=True)
        
        with col2:
            st.write("**Matriks Normalisasi Terbobot (Y)**")
            df_Y_display = pd.DataFrame(
                st.session_state.Y, 
                index=alternatives, 
                columns=criteria
            ).round(4)
            st.dataframe(df_Y_display, use_container_width=True)
        
        with col3:
            st.write("**Nilai Preferensi**")
            st.dataframe(df_preference.round(4), use_container_width=True)
    
    # Saran berdasarkan hasil
    st.subheader("💡 Rekomendasi")
    st.write("""
    1. **Pertimbangkan jurusan dengan nilai tertinggi** sebagai pilihan utama
    2. **Evaluasi kriteria** yang paling berpengaruh pada hasil
    3. **Lakukan penyesuaian bobot** jika diperlukan sesuai prioritas pribadi
    4. **Kombinasikan dengan pertimbangan subjektif** seperti minat dan bakat
    """)

with tab4:
    st.header("ℹ️ Tentang Metode MOORA")
    
    st.markdown("""
    ## Metode MOORA (Multi-Objective Optimization on the Basis of Ratio Analysis)
    
    **MOORA** adalah metode optimasi multi-tujuan yang dikembangkan oleh **Brauers dan Zavadkas (2006)**. 
    Metode ini digunakan untuk menyelesaikan masalah pengambilan keputusan dengan banyak kriteria yang saling bertentangan.
    
    ### Karakteristik Utama:
    1. **Multi-Kriteria**: Dapat menangani banyak kriteria sekaligus
    2. **Sederhana**: Perhitungan matematis yang mudah dipahami
    3. **Fleksibel**: Dapat diterapkan di berbagai bidang
    4. **Objektif**: Hasil berdasarkan perhitungan kuantitatif
    
    ### Langkah-langkah MOORA:
    
    #### 1. Matriks Keputusan (X)
    Matriks awal yang berisi nilai alternatif untuk setiap kriteria.
    
    #### 2. Normalisasi Matriks
    $$ x_{ij}^* = \\frac{x_{ij}}{\\sqrt{\\sum_{i=1}^{m} x_{ij}^2}} $$
    
    #### 3. Normalisasi Terbobot
    $$ y_{ij} = w_j \\cdot x_{ij}^* $$
    
    #### 4. Nilai Preferensi
    $$ y_i^* = \\sum_{j \\in benefit} y_{ij} - \\sum_{j \\in cost} y_{ij} $$
    
    ### Kelebihan dan Kekurangan
    
    | Kelebihan | Kekurangan |
    |-----------|------------|
    | ✅ Mudah diimplementasi | ❌ Tidak menentukan bobot secara otomatis |
    | ✅ Hasil objektif | ❌ Bergantung pada akurasi input data |
    | ✅ Dapat menangani kriteria bertentangan | ❌ Perlu penentuan bobot yang tepat |
    | ✅ Aplikasi luas di berbagai bidang | |
    
    ### Aplikasi dalam Pemilihan Jurusan
    Metode MOORA cocok untuk pemilihan jurusan karena:
    - Dapat mempertimbangkan berbagai faktor (minat, biaya, peluang karir, dll.)
    - Memberikan hasil yang terukur dan objektif
    - Membantu mengurangi subjektivitas dalam pengambilan keputusan
    """)
    
   
