
from flask import Flask, render_template, request, flash, send_from_directory
import secrets
import re

app = Flask(__name__)
app.secret_key = "generator-kode-diskon-kelompok-16"
@app.route("/style.css")
def serve_css():
    return send_from_directory("public", "style.css")
# =========================================================
# KONFIGURASI METODE MODULO
# =========================================================

PREFIX = "DSK"

BOBOT_MODULO_10 = [1, 3, 7, 9, 1, 3, 7, 9]
BOBOT_MODULO_11 = [1, 2, 3, 4, 5, 6, 7, 8]


# =========================================================
# FUNGSI PEMILIHAN METODE
# =========================================================

def ambil_metode(metode):
    """
    Mengambil konfigurasi berdasarkan metode yang dipilih.
    """

    metode = str(metode).strip()

    if metode == "10":
        return 10, BOBOT_MODULO_10

    if metode == "11":
        return 11, BOBOT_MODULO_11

    raise ValueError("Metode harus berupa Modulo 10 atau Modulo 11.")


# =========================================================
# FUNGSI PERHITUNGAN CHECK DIGIT
# =========================================================

def hitung_check_digit(delapan_digit, metode):
    """
    Menghitung check digit berdasarkan metode modulo.
    """

    modulus, bobot = ambil_metode(metode)

    if not re.fullmatch(r"\d{8}", str(delapan_digit)):
        raise ValueError("Kode dasar harus terdiri dari 8 angka.")

    total = sum(
        int(digit) * bobot[index]
        for index, digit in enumerate(delapan_digit)
    )

    return (-total) % modulus


# =========================================================
# FUNGSI FORMAT CHECK DIGIT
# =========================================================

def format_check_digit(check_digit, metode):
    """
    Mengubah nilai check digit menjadi format tampilan.
    Pada Modulo 11, nilai 10 ditampilkan sebagai X.
    """

    modulus, _ = ambil_metode(metode)

    if modulus == 11 and check_digit == 10:
        return "X"

    return str(check_digit)


# =========================================================
# FUNGSI MEMBACA CHECK DIGIT
# =========================================================

def baca_check_digit(check_digit, metode):
    """
    Membaca check digit dari kode diskon.
    """

    modulus, _ = ambil_metode(metode)

    check_digit = str(check_digit).upper()

    if check_digit == "X" and modulus == 11:
        return 10

    if check_digit.isdigit():
        nilai = int(check_digit)

        if 0 <= nilai < modulus:
            return nilai

    raise ValueError("Check digit tidak sesuai dengan metode yang dipilih.")


# =========================================================
# FUNGSI MEMBUAT KODE DISKON
# =========================================================

def buat_kode_diskon(metode):
    """
    Membuat kode diskon dengan 8 digit angka acak
    dan 1 check digit.
    """

    ambil_metode(metode)

    delapan_digit = "".join(
        str(secrets.randbelow(10))
        for _ in range(8)
    )

    check_digit = hitung_check_digit(delapan_digit, metode)

    check_digit_format = format_check_digit(
        check_digit,
        metode
    )

    kode = f"{PREFIX}-{delapan_digit}-{check_digit_format}"

    return kode


# =========================================================
# FUNGSI VALIDASI KODE DISKON
# =========================================================

def validasi_kode_diskon(kode, metode):
    """
    Memeriksa format dan kebenaran check digit.
    """

    modulus, bobot = ambil_metode(metode)

    kode = str(kode).strip().upper()

    pola = r"^DSK-(\d{8})-([0-9X])$"

    hasil = re.fullmatch(pola, kode)

    if not hasil:
        return False

    delapan_digit = hasil.group(1)
    check_digit_teks = hasil.group(2)

    try:
        check_digit = baca_check_digit(
            check_digit_teks,
            metode
        )
    except ValueError:
        return False

    total = sum(
        int(digit) * bobot[index]
        for index, digit in enumerate(delapan_digit)
    )

    return (total + check_digit) % modulus == 0


# =========================================================
# FUNGSI MEMBUAT ITEM PENGUJIAN
# =========================================================

def buat_item_pengujian(nomor, kategori, kode, metode, harapan):
    """
    Membuat satu data pengujian dengan informasi hasil
    sistem, hasil harapan, dan status pengujian.
    """

    hasil = validasi_kode_diskon(kode, metode)

    return {
        "nomor": nomor,
        "kategori": kategori,
        "kode": kode,

        # Hasil validasi asli dalam bentuk boolean
        "hasil": hasil,
        "harapan": harapan,

        # Hasil validasi dalam bentuk teks
        "hasil_sistem": "Valid" if hasil else "Tidak Valid",
        "hasil_harapan": "Valid" if harapan else "Tidak Valid",

        # Perbandingan hasil sistem dengan hasil harapan
        "status_pengujian": (
            "Sesuai" if hasil == harapan else "Tidak Sesuai"
        )
    }


# =========================================================
# FUNGSI MEMBUAT DATA PENGUJIAN
# =========================================================

def buat_data_pengujian(metode):
    """
    Menyiapkan 20 skenario pengujian untuk satu metode.

    Pembagian:
    1-6   : Kode valid
    7-10  : Mengubah satu digit
    11-14 : Menukar posisi digit berdekatan
    15-18 : Mengubah check digit
    19    : Prefix salah
    20    : Kode tidak lengkap
    """

    data_uji = []

    angka_dasar = [
        "12345678",
        "23456789",
        "34567890",
        "45678901",
        "56789012",
        "67890123"
    ]

    # -----------------------------------------------------
    # 1-6: Kode valid
    # -----------------------------------------------------

    for index, angka in enumerate(angka_dasar, start=1):

        check_digit = hitung_check_digit(angka, metode)

        check_format = format_check_digit(
            check_digit,
            metode
        )

        kode = f"{PREFIX}-{angka}-{check_format}"

        data_uji.append(
            buat_item_pengujian(
                index,
                "Valid",
                kode,
                metode,
                True
            )
        )

    # -----------------------------------------------------
    # 7-10: Mengubah satu digit
    # -----------------------------------------------------

    for index in range(4):

        angka = list(angka_dasar[index])
        angka[index] = str((int(angka[index]) + 1) % 10)

        angka_ubah = "".join(angka)

        check_digit = hitung_check_digit(
            angka_dasar[index],
            metode
        )

        check_format = format_check_digit(
            check_digit,
            metode
        )

        kode = f"{PREFIX}-{angka_ubah}-{check_format}"

        data_uji.append(
            buat_item_pengujian(
                7 + index,
                "Ubah satu digit",
                kode,
                metode,
                False
            )
        )

    # -----------------------------------------------------
    # 11-14: Menukar posisi digit berdekatan
    # -----------------------------------------------------

    for index in range(4):

        angka = list(angka_dasar[index])

        angka[index], angka[index + 1] = (
            angka[index + 1],
            angka[index]
        )

        angka_ubah = "".join(angka)

        check_digit = hitung_check_digit(
            angka_dasar[index],
            metode
        )

        check_format = format_check_digit(
            check_digit,
            metode
        )

        kode = f"{PREFIX}-{angka_ubah}-{check_format}"

        data_uji.append(
            buat_item_pengujian(
                11 + index,
                "Tukar posisi digit",
                kode,
                metode,
                False
            )
        )

    # -----------------------------------------------------
    # 15-18: Mengubah check digit
    # -----------------------------------------------------

    modulus, _ = ambil_metode(metode)

    for index in range(4):

        angka = angka_dasar[index]

        check_digit = hitung_check_digit(
            angka,
            metode
        )

        check_digit_ubah = (check_digit + 1) % modulus

        check_format = format_check_digit(
            check_digit_ubah,
            metode
        )

        kode = f"{PREFIX}-{angka}-{check_format}"

        data_uji.append(
            buat_item_pengujian(
                15 + index,
                "Ubah check digit",
                kode,
                metode,
                False
            )
        )

    # -----------------------------------------------------
    # 19: Prefix salah
    # -----------------------------------------------------

    angka = "28374651"

    check_digit = hitung_check_digit(
        angka,
        metode
    )

    check_format = format_check_digit(
        check_digit,
        metode
    )

    kode = f"ABC-{angka}-{check_format}"

    data_uji.append(
        buat_item_pengujian(
            19,
            "Prefix salah",
            kode,
            metode,
            False
        )
    )

    # -----------------------------------------------------
    # 20: Kode tidak lengkap
    # -----------------------------------------------------

    kode = "DSK-59182734"

    data_uji.append(
        buat_item_pengujian(
            20,
            "Kode tidak lengkap",
            kode,
            metode,
            False
        )
    )

    return data_uji


# =========================================================
# FUNGSI MENJALANKAN PENGUJIAN
# =========================================================

def jalankan_pengujian(metode):
    """
    Menjalankan seluruh 20 skenario pengujian.
    """

    data_uji = buat_data_pengujian(metode)

    jumlah_pengujian = len(data_uji)

    jumlah_berhasil = sum(
        1
        for data in data_uji
        if data["hasil"] == data["harapan"]
    )

    jumlah_gagal = jumlah_pengujian - jumlah_berhasil

    persentase = (
        jumlah_berhasil / jumlah_pengujian * 100
        if jumlah_pengujian > 0
        else 0
    )

    return {
        "metode": f"Modulo {metode}",
        "data": data_uji,
        "total": jumlah_pengujian,
        "berhasil": jumlah_berhasil,
        "gagal": jumlah_gagal,
        "persentase": round(persentase, 2)
    }


# =========================================================
# ROUTE HALAMAN UTAMA
# =========================================================

@app.route("/", methods=["GET", "POST"])
def index():

    hasil_generator = None
    hasil_validasi = None

    metode = "10"

    if request.method == "POST":

        aksi = request.form.get("aksi")
        metode = request.form.get("metode", "10")

        try:
            ambil_metode(metode)

            if aksi == "generate":

                hasil_generator = buat_kode_diskon(metode)

            elif aksi == "validate":

                kode = request.form.get("kode", "")

                hasil_validasi = validasi_kode_diskon(
                    kode,
                    metode
                )

        except ValueError as error:

            flash(str(error), "error")

    return render_template(
        "index.html",
        hasil_generator=hasil_generator,
        hasil_validasi=hasil_validasi,
        metode=metode
    )


# =========================================================
# ROUTE HALAMAN PENGUJIAN
# =========================================================

@app.route("/pengujian")
def pengujian():

    hasil_modulo_10 = jalankan_pengujian("10")
    hasil_modulo_11 = jalankan_pengujian("11")

    return render_template(
        "pengujian.html",
        hasil_modulo_10=hasil_modulo_10,
        hasil_modulo_11=hasil_modulo_11
    )


# =========================================================
# MENJALANKAN APLIKASI
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)
