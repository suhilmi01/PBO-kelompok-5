"""Aplikasi pencari partner/lawan olahraga berbasis lokasi (console)."""
from abc import ABC, abstractmethod
from math import asin, cos, radians, sin, sqrt


class Lokasi:
    def __init__(self, latitude, longitude):
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            raise ValueError("Koordinat di luar jangkauan")
        self.__latitude = latitude
        self.__longitude = longitude

    def hitung_jarak(self, lain):
        d_lat = radians(lain.__latitude - self.__latitude)
        d_lon = radians(lain.__longitude - self.__longitude)
        a = (sin(d_lat / 2) ** 2
             + cos(radians(self.__latitude))
             * cos(radians(lain.__latitude))
             * sin(d_lon / 2) ** 2)
        return 6371 * 2 * asin(sqrt(a))  # km


class Pengguna(ABC):
    def __init__(self, id_pengguna, nama, password):
        self.__id_pengguna = id_pengguna
        self.__nama = nama
        self.password = password  # lewat setter

    @property
    def id_pengguna(self):
        return self.__id_pengguna

    @property
    def nama(self):
        return self.__nama

    @property
    def password(self):
        raise AttributeError("Password tidak boleh dibaca")

    @password.setter
    def password(self, nilai):
        if len(nilai) < 6:
            raise ValueError("Password minimal 6 karakter")
        self.__password = nilai

    def login(self, id_pengguna, password):
        return (self.__id_pengguna == id_pengguna
                and self.__password == password)

    @abstractmethod
    def tampilkan_menu(self):
        pass


class Atlet(Pengguna):
    def __init__(self, id_pengguna, nama, password,
                 olahraga, level, lokasi):
        super().__init__(id_pengguna, nama, password)
        self.ubah_profil(olahraga, level, lokasi)
        self.aktif = True

    def ubah_profil(self, olahraga, level, lokasi):
        self.__olahraga = olahraga
        self.__level = level
        self.__lokasi = lokasi

    @property
    def olahraga(self):
        return self.__olahraga

    @property
    def level(self):
        return self.__level

    @property
    def lokasi(self):
        return self.__lokasi

    def login(self, id_pengguna, password):
        return self.aktif and super().login(id_pengguna, password)

    def tampilkan_menu(self):
        print("\n1. Cari partner/lawan  2. Kirim ajakan  3. Respons ajakan"
              "\n4. Riwayat ajakan      5. Ubah profil   0. Logout")


class Admin(Pengguna):
    def nonaktifkan(self, atlet):
        atlet.aktif = False

    def tampilkan_menu(self):
        print("\n1. Lihat atlet  2. Nonaktifkan akun  0. Logout")


class Ajakan:
    jumlah_ajakan = 0  # atribut class (static)

    def __init__(self, pengirim, penerima, jenis, jadwal, tempat):
        Ajakan.jumlah_ajakan += 1
        self.nomor = Ajakan.jumlah_ajakan
        self.pengirim = pengirim
        self.penerima = penerima
        self.jenis = jenis
        self.jadwal = jadwal
        self.tempat = tempat
        self.__status = "Menunggu"

    @property
    def status(self):
        return self.__status

    def __ubah_status(self, baru):
        if self.__status != "Menunggu":
            raise ValueError("Ajakan sudah direspons")
        self.__status = baru

    def terima(self):
        self.__ubah_status("Diterima")

    def tolak(self):
        self.__ubah_status("Ditolak")

    def __str__(self):
        return (f"#{self.nomor} {self.pengirim.nama} -> {self.penerima.nama}"
                f" | {self.jenis} | {self.jadwal} di {self.tempat}"
                f" | {self.status}")


class IPencocokan(ABC):
    @abstractmethod
    def cocokkan(self, pencari, daftar, olahraga, radius_km, level=None):
        pass


class PencocokanJarak(IPencocokan):
    def cocokkan(self, pencari, daftar, olahraga, radius_km, level=None):
        def jarak(atlet):
            return pencari.lokasi.hitung_jarak(atlet.lokasi)

        hasil = [
            a for a in daftar
            if a is not pencari and a.aktif
            and a.olahraga.lower() == olahraga.lower()
            and (level is None or a.level.lower() == level.lower())
            and jarak(a) <= radius_km
        ]
        return sorted(hasil, key=jarak)


# ---------- menu aplikasi ----------
LEVEL = ("Pemula", "Menengah", "Mahir")

# titik perkiraan tiap daerah: (nama, latitude, longitude)
DAERAH = (
    ("Kota Yogyakarta", -7.7956, 110.3695),
    ("Depok, Sleman", -7.7620, 110.3960),
    ("Mlati, Sleman", -7.7390, 110.3330),
    ("Gamping, Sleman", -7.8000, 110.3200),
    ("Godean, Sleman", -7.7690, 110.2940),
    ("Kasihan, Bantul", -7.8200, 110.3300),
    ("Sewon, Bantul", -7.8450, 110.3620),
    ("Bantul Kota", -7.8880, 110.3290),
)


def isi(teks):
    while True:
        nilai = input(teks).strip()
        if nilai:
            return nilai
        print("Tidak boleh kosong.")


def isi_level(teks, boleh_kosong=False):
    while True:
        nilai = input(teks).strip().capitalize()
        if nilai in LEVEL:
            return nilai
        if boleh_kosong and not nilai:
            return None
        print("Pilih: " + ", ".join(LEVEL))


def pilih_lokasi():
    print("Daerah tempat tinggal:")
    for nomor, (nama, _, _) in enumerate(DAERAH, 1):
        print(f"  {nomor}. {nama}")
    while True:
        pilih = input("Nomor daerah: ").strip()
        if pilih.isdecimal() and 1 <= int(pilih) <= len(DAERAH):
            _, latitude, longitude = DAERAH[int(pilih) - 1]
            return Lokasi(latitude, longitude)
        print("Nomor tidak ada di daftar.")


def isi_profil():
    olahraga = isi("Olahraga: ")
    level = isi_level("Level (Pemula/Menengah/Mahir): ")
    return olahraga, level, pilih_lokasi()


def menu_atlet(saya, pengguna, ajakan):
    atlet = [p for p in pengguna if isinstance(p, Atlet)]
    while True:
        saya.tampilkan_menu()
        pilih = input("Pilih: ").strip()
        try:
            if pilih == "0":
                return
            elif pilih == "1":
                olahraga = isi("Olahraga: ")
                radius = float(isi("Radius (km): "))
                level = isi_level("Level (kosongkan = semua): ", True)
                hasil = PencocokanJarak().cocokkan(
                    saya, atlet, olahraga, radius, level)
                for a in hasil:
                    km = saya.lokasi.hitung_jarak(a.lokasi)
                    print(f"{a.id_pengguna} - {a.nama} ({a.level}) {km:.1f} km")
                if not hasil:
                    print("Tidak ditemukan, coba perbesar radius.")
            elif pilih == "2":
                tujuan = isi("ID atlet tujuan: ")
                penerima = next((a for a in atlet if a.id_pengguna == tujuan
                                 and a.aktif and a is not saya), None)
                if penerima is None:
                    print("Atlet tidak ditemukan.")
                    continue
                jenis = isi("Jenis (Partner/Lawan): ").capitalize()
                if jenis not in ("Partner", "Lawan"):
                    print("Jenis harus Partner atau Lawan.")
                    continue
                ajakan.append(Ajakan(saya, penerima, jenis,
                                     isi("Jadwal: "), isi("Tempat: ")))
                print("Ajakan terkirim.")
            elif pilih == "3":
                masuk = [j for j in ajakan
                         if j.penerima is saya and j.status == "Menunggu"]
                if not masuk:
                    print("Tidak ada ajakan menunggu.")
                    continue
                print(*masuk, sep="\n")
                nomor = int(isi("Nomor ajakan: "))
                dipilih = next((j for j in masuk if j.nomor == nomor), None)
                jawab = isi("Terima? (y/t): ").lower()
                if dipilih is None or jawab not in ("y", "t"):
                    print("Pilihan tidak valid.")
                    continue
                dipilih.terima() if jawab == "y" else dipilih.tolak()
                print("Status:", dipilih.status)
            elif pilih == "4":
                riwayat = [j for j in ajakan
                           if saya in (j.pengirim, j.penerima)]
                print(*riwayat or ["Belum ada ajakan."], sep="\n")
            elif pilih == "5":
                saya.ubah_profil(*isi_profil())
                print("Profil diperbarui.")
        except ValueError as e:
            print("Gagal:", e)


def menu_admin(admin, pengguna):
    while True:
        admin.tampilkan_menu()
        pilih = input("Pilih: ").strip()
        atlet = [p for p in pengguna if isinstance(p, Atlet)]
        if pilih == "0":
            return
        elif pilih == "1":
            for a in atlet:
                print(a.id_pengguna, a.nama, "aktif" if a.aktif else "nonaktif")
        elif pilih == "2":
            tujuan = isi("ID atlet: ")
            for a in atlet:
                if a.id_pengguna == tujuan:
                    admin.nonaktifkan(a)
                    print("Akun dinonaktifkan.")
                    break
            else:
                print("Atlet tidak ditemukan.")


def main():
    # data contoh (sekitar Yogyakarta)
    pengguna = [
        Admin("admin", "Admin", "admin123"),
        Atlet("budi", "Budi", "rahasia", "Badminton", "Pemula",
              Lokasi(-7.8100, 110.3200)),
        Atlet("sari", "Sari", "rahasia", "Badminton", "Menengah",
              Lokasi(-7.7950, 110.3600)),
    ]
    ajakan = []
    while True:
        print("\n1. Login  2. Registrasi  0. Keluar")
        pilih = input("Pilih: ").strip()
        if pilih == "0":
            break
        elif pilih == "1":
            uid, sandi = isi("ID: "), isi("Password: ")
            user = next((p for p in pengguna if p.login(uid, sandi)), None)
            if user is None:
                print("Login gagal.")
            elif isinstance(user, Admin):
                menu_admin(user, pengguna)
            else:
                menu_atlet(user, pengguna, ajakan)
        elif pilih == "2":
            try:
                uid = isi("ID baru: ")
                if any(p.id_pengguna == uid for p in pengguna):
                    print("ID sudah dipakai.")
                    continue
                pengguna.append(Atlet(uid, isi("Nama: "),
                                      isi("Password: "), *isi_profil()))
                print("Registrasi berhasil.")
            except ValueError as e:
                print("Gagal:", e)


if __name__ == "__main__":
    main()
