import streamlit as st

st.set_page_config(page_title="Simulator rehabilitasi mangrove", page_icon="🌿", layout="wide")

AMBANG_NDWI = -0.56
ATURAN = [
    {"id": "R1", "jika": "Kondisi rusak", "maka": "Tanam bibit mangrove (rehabilitasi aktif)",
     "grup": "Tanam bibit mangrove", "cfh": 0.80, "cocok": lambda k, tinggi: k == "rusak"},
    {"id": "R2", "jika": "Kondisi rusak dan lokasi relatif kering", "maka": "Tanam bibit, karena tanah tidak terendam berlebihan",
     "grup": "Tanam bibit mangrove", "cfh": 0.60, "cocok": lambda k, tinggi: k == "rusak" and not tinggi},
    {"id": "R3", "jika": "Kondisi rusak dan lokasi tergenang", "maka": "Perbaiki aliran air lebih dulu sebelum menanam",
     "grup": "Perbaiki aliran air sebelum menanam", "cfh": 0.70, "cocok": lambda k, tinggi: k == "rusak" and tinggi},
    {"id": "R4", "jika": "Kondisi sedang", "maka": "Perkaya jenis tanaman dan sulam yang mati",
     "grup": "Perkaya jenis dan sulam tanaman", "cfh": 0.70, "cocok": lambda k, tinggi: k == "sedang"},
    {"id": "R5", "jika": "Kondisi baik", "maka": "Jaga dan pantau secara berkala",
     "grup": "Jaga dan pantau secara berkala", "cfh": 0.90, "cocok": lambda k, tinggi: k == "baik"},
]

def koma(x, d=3):
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")

def persen(x):
    return f"{x*100:.1f}".replace(".", ",") + "%"

# ---------- nilai awal dan tombol contoh ----------
st.session_state.setdefault("kelas", "rusak")
st.session_state.setdefault("prob", 82)
st.session_state.setdefault("ndwi", -60)

def pakai_contoh(kelas, prob, ndwi):
    st.session_state.kelas, st.session_state.prob, st.session_state.ndwi = kelas, prob, ndwi

# ---------- tampilan ----------
st.title("Simulator rekomendasi rehabilitasi mangrove")
st.write("Pilih kondisi sepetak hutan mangrove, lalu lihat langkah perbaikan yang disarankan dan alasannya.")

kiri, kanan = st.columns([1, 1.6], gap="large")

with kiri:
    st.subheader("1. Isi kondisi lokasi")
    kelas = st.radio("Kondisi mangrove menurut pemetaan satelit", ["baik", "sedang", "rusak"],
                     key="kelas", horizontal=True,
                     help="Menurut Kepmen LH 201/2004: baik bila tajuk menutup lebih dari 75%, rusak bila kurang dari 50%.")
    prob = st.slider("Seberapa yakin pemetaan itu? (%)", 34, 100, key="prob")
    ndwi100 = st.slider("Kadar air di lokasi (NDWI × 100; kiri lebih kering, kanan lebih tergenang)", -90, -20, key="ndwi")
    ndwi = ndwi100 / 100
    tinggi = ndwi > AMBANG_NDWI
    st.caption(f"NDWI {koma(ndwi, 2)}: lokasi {'relatif tergenang' if tinggi else 'relatif kering'} (batas −0,56).")

    st.write("Coba contoh")
    c1, c2 = st.columns(2)
    c1.button("Contoh di paper", on_click=pakai_contoh, args=("rusak", 82, -60), use_container_width=True)
    c2.button("Rusak dan tergenang", on_click=pakai_contoh, args=("rusak", 74, -48), use_container_width=True)
    c3, c4 = st.columns(2)
    c3.button("Sedang", on_click=pakai_contoh, args=("sedang", 55, -64), use_container_width=True)
    c4.button("Baik", on_click=pakai_contoh, args=("baik", 90, -70), use_container_width=True)

# ---------- perhitungan ----------
p = prob / 100
menyala = []
for r in ATURAN:
    on = r["cocok"](kelas, tinggi)
    if on:
        menyala.append({**r, "cf": r["cfh"] * p})

grup = {}
for r in menyala:
    grup.setdefault(r["grup"], []).append(r)

hasil, catatan = [], []
for nama, rs in grup.items():
    rs.sort(key=lambda r: r["cf"], reverse=True)
    cf = rs[0]["cf"]
    if len(rs) > 1:
        awal = cf
        for r in rs[1:]:
            cf = cf + r["cf"] * (1 - cf)
        catatan.append(f"**{nama}**: {koma(awal)} + {koma(rs[1]['cf'])} × (1 − {koma(awal)}) = **{koma(cf)}**")
    hasil.append({"nama": nama, "cf": cf, "rs": rs})
hasil.sort(key=lambda h: h["cf"], reverse=True)

with kanan:
    st.subheader("2. Saran untuk lokasi ini")
    for i, h in enumerate(hasil):
        with st.container(border=True):
            st.caption("Saran utama" if i == 0 else "Bisa dipertimbangkan juga")
            st.markdown(f"### {h['nama']}")
            st.metric("Tingkat keyakinan saran", persen(h["cf"]))
            st.progress(min(h["cf"], 1.0))

    st.markdown("**Mengapa saran ini?**")
    kalimat = f"Pemetaan satelit menilai lokasi ini **{kelas}** dengan keyakinan **{prob}%**"
    kalimat += f", dan lokasinya {'relatif tergenang' if tinggi else 'relatif kering'}." if kelas == "rusak" else "."
    st.write(kalimat)
    for r in menyala:
        st.write(f"- **{r['id']}**: {r['jika'].lower()} → {r['maka'].lower()}.")
    if any(len(h["rs"]) > 1 for h in hasil):
        st.write("Dua aturan sama-sama menyarankan menanam, jadi keyakinannya lebih tinggi daripada satu aturan saja.")
    if len(hasil) > 1:
        st.write("Pada lokasi rusak yang tergenang, aturan menyarankan memperbaiki aliran air lebih dulu sebelum menanam.")

    with st.expander("Lihat cara menghitungnya"):
        st.caption("Aturan yang cocok akan menyala, lalu bobotnya dikalikan tingkat keyakinan pemetaan.")
        for r in ATURAN:
            on = r["cocok"](kelas, tinggi)
            teks = f"**{r['id']}** — jika {r['jika'].lower()}, maka {r['maka'].lower()}. Bobot {koma(r['cfh'], 2)}"
            if on:
                teks += f" × keyakinan {koma(p, 2)} = **{koma(r['cfh'] * p)}** (menyala)"
            else:
                teks += " (tidak cocok)"
            st.write(teks)
        if catatan:
            st.write("Dua aturan menyarankan hal yang sama, jadi keyakinannya digabung supaya saling menguatkan:")
            for c in catatan:
                st.write(c)

    with st.expander("Arti istilah"):
        st.write("**Tingkat keyakinan saran**: seberapa kuat dasar saran ini, 0% sampai 100%. Bukan peluang berhasil di lapangan.")
        st.write("**Bobot aturan**: perkiraan seberapa dapat dipercaya sebuah aturan. Di sini masih angka contoh.")
        st.write("**NDWI**: angka dari citra satelit yang menunjukkan seberapa banyak air di suatu tempat.")
        st.write("**Menyala**: aturan itu cocok dengan kondisi yang Anda isi.")

st.caption("Dibuat dari penelitian pemetaan kondisi mangrove di pesisir Kendari dengan citra satelit terbuka dan pembelajaran mesin.")
