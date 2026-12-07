import streamlit as st

st.set_page_config(page_title="CUANLY", layout="centered")
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

if "catatan" not in st.session_state:
    st.session_state.catatan = []

if "batas" not in st.session_state:
    st.session_state.batas = {
        "Makan": 0,
        "Transportasi": 0,
        "Kos & Tagihan": 0,
        "Jajan & Kopi": 0,
        "Lainnya": 0,
    }


def rupiah(angka):
    return "Rp " + f"{int(angka):,}".replace(",", ".")


def hitung_total(daftar):
    masuk = 0
    keluar = 0
    for d in daftar:
        if d["jenis"] == "Pemasukan":
            masuk = masuk + d["jumlah"]
        else:
            keluar = keluar + d["jumlah"]
    saldo = masuk - keluar
    return masuk, keluar, saldo


def cek_kondisi(masuk, keluar):
    if masuk == 0 and keluar == 0:
        return "Belum ada catatan", "isi pemasukan dan pengeluaran."
    elif masuk == 0:
        return "Minus", "Belum ada pemasukan yang dicatat, tapi sudah ada pengeluaran."

    persen = (keluar / masuk) * 100
    if persen > 100:
        return "Boros / Minus", "Pengeluaran sudah lewat dari pemasukan, kurangi jajan dulu."
    elif persen >= 80:
        return "Hati-hati", "Uang terpakai sudah lebih dari 80%, tahan belanja sampai akhir bulan."
    elif persen >= 50:
        return "Cukup Aman", "Masih aman, tapi tetap pantau pengeluaran harian."
    else:
        return "Aman Banget", "Sisa uang masih banyak, sisanya bisa langsung ditabung."


def simulasi_nabung(uang_awal, nabung_per_bulan, target):
    tabungan = uang_awal
    bulan = 0
    hasil_tiap_bulan = []

    if nabung_per_bulan <= 0 and tabungan < target:
        return False, 0, tabungan, hasil_tiap_bulan

    while tabungan < target and bulan < 120:
        bulan = bulan + 1
        tabungan = tabungan + nabung_per_bulan
        hasil_tiap_bulan.append({"Bulan ke": bulan, "Total Terkumpul": rupiah(tabungan)})

    return tabungan >= target, bulan, tabungan, hasil_tiap_bulan


st.title("CUANLY")
st.caption("Aplikasi kontrol pemasukan dan pengeluaran pribadi")

menu = st.sidebar.radio(
    "Halaman",
    [
        "1. Ringkasan",
        "2. Catat Pemasukan / Pengeluaran",
        "3. Batas Pengeluaran",
        "4. Target Tabungan",
    ],
)

total_masuk, total_keluar, sisa_saldo = hitung_total(st.session_state.catatan)
status, pesan = cek_kondisi(total_masuk, total_keluar)

if menu == "1. Ringkasan":
    st.subheader("Ringkasan Uang Bulan Ini")
    st.write("Selamat datang di CUANLY!")
    st.write("Aplikasi ini membantu Anda mengelola pemasukan dan pengeluaran pribadi dengan lebih baik.")
    
    c1, c2, c3 = st.columns(3)
    c1.metric("Pemasukan", rupiah(total_masuk))
    c2.metric("Pengeluaran", rupiah(total_keluar))
    c3.metric("Sisa Saldo", rupiah(sisa_saldo))

    st.info(f"Status: {status} — {pesan}")
    st.write("Catatan Terakhir:")
    st.table(st.session_state.catatan)

elif menu == "2. Catat Pemasukan / Pengeluaran":
    st.subheader("Tambah Pemasukan / Pengeluaran")
    with st.form("tambah_data"):
        nama = st.text_input("Keterangan")
        jenis = st.selectbox("Jenis", ["", "Pengeluaran", "Pemasukan"])
        kategori = st.selectbox(
            "Kategori",
            ["", "Makan", "Transportasi", "Kos & Tagihan", "Jajan & Kopi", "Pemasukan", "Lainnya"],
        )
        jumlah = st.number_input("Nominal (Rp)", min_value=0, step=1000, value=0)
        tombol = st.form_submit_button("Simpan")

        if tombol:
            if nama.strip() == "":
                st.warning("Isi keterangan terlebih dahulu.")
            else:
                st.session_state.catatan.append(
                    {"nama": nama, "jenis": jenis, "kategori": kategori, "jumlah": int(jumlah)}
                )
                st.success("Sudah masuk ke catatan.")

    st.write("Semua Catatan:")
    st.table(st.session_state.catatan)

elif menu == "3. Batas Pengeluaran":
    st.subheader("Atur Batas Tiap Kategori")
    for kat, batas_lama in st.session_state.batas.items():
        kepakai = 0
        for item in st.session_state.catatan:
            if item["jenis"] == "Pengeluaran" and item["kategori"] == kat:
                kepakai = kepakai + item["jumlah"]

        batas_baru = st.number_input(
            f"Batas {kat}", min_value=0, step=25000, value=batas_lama, key=kat
        )
        st.session_state.batas[kat] = int(batas_baru)

        if batas_baru > 0:
            persen = (kepakai / batas_baru) * 100
            if persen > 100:
                st.error(f"{kat}: {rupiah(kepakai)} / {rupiah(batas_baru)} (Lewat batas)")
            elif persen >= 80:
                st.warning(f"{kat}: {rupiah(kepakai)} / {rupiah(batas_baru)} (Hampir habis)")
            else:
                st.success(f"{kat}: {rupiah(kepakai)} / {rupiah(batas_baru)} (Aman)")

elif menu == "4. Target Tabungan":
    st.subheader("Hitung Lama Nabung")
    awal = st.number_input("Uang sekarang (Rp)", min_value=0, step=50000, value=max(0, sisa_saldo))
    per_bulan = st.number_input("Nabung tiap bulan (Rp)", min_value=0, step=50000, value=0)
    target = st.number_input("Target yang mau dicapai (Rp)", min_value=0, step=100000, value=0)


    bisa, lama_bulan, akhir, rincian = simulasi_nabung(awal, per_bulan, target)
    if bisa:
        st.success(f"Tercapai dalam {lama_bulan} bulan. Total uang nanti: {rupiah(akhir)}")
        if len(rincian) > 0:
            st.table(rincian)
    else:
        st.warning("Belum bisa tercapai, isi nominal nabung per bulannya dulu.")


