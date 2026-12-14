import asyncio
import json
import os
import sys
from datetime import datetime
import aiohttp
import discord


class Yapilandirma:
    API_SURUM = "v9"
    TEMEL_URL = f"https://discord.com/api/{API_SURUM}"
    AYAR_DOSYASI = "cheat_blox_ayarlar.json"
    LOG_DOSYASI = "cheat_blox_log.txt"
    VARSAYILAN_KONUM = "quest_home_desktop"
    KONUM_ADAYLARI = [
        "quest_home_desktop",
        "quest_home_mobile",
        "discord_client",
        "quest_badge",
        "gift_inventory",
        "activity_panel",
    ]
    USER_AGENT = (
        "Mozilla/5.0 (Linux; Android 14; Mobile) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/130.0.0.0 Mobile Safari/537.36"
    )


class KayitVeLogYoneticisi:
    def __init__(
        self,
        ayar_dosyasi: str = Yapilandirma.AYAR_DOSYASI,
        log_dosyasi: str = Yapilandirma.LOG_DOSYASI,
    ):
        self.ayar_dosyasi = ayar_dosyasi
        self.log_dosyasi = log_dosyasi

    def varsayilan_ayarlar(self) -> dict:
        return {
            "token": "",
            "son_gorev_id": "",
            "son_konum": Yapilandirma.VARSAYILAN_KONUM,
            "otomatik_bekleme": 6.0,
            "gecmis": [],
        }

    def yukle(self) -> dict:
        if not os.path.exists(self.ayar_dosyasi):
            return self.varsayilan_ayarlar()
        try:
            with open(self.ayar_dosyasi, "r", encoding="utf-8") as f:
                veri = json.load(f)
                if isinstance(veri, dict):
                    temel = self.varsayilan_ayarlar()
                    temel.update(veri)
                    if not isinstance(temel.get("gecmis"), list):
                        temel["gecmis"] = []
                    return temel
        except Exception:
            pass
        return self.varsayilan_ayarlar()

    def kaydet(self, veri: dict) -> None:
        try:
            with open(self.ayar_dosyasi, "w", encoding="utf-8") as f:
                json.dump(veri, f, ensure_ascii=False, indent=2)
        except Exception as exc:
            print(f"[UYARI] Ayar dosyasi kaydedilemedi: {exc}")

    def log_yaz(self, seviye: str, mesaj: str) -> None:
        zaman = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        satir = f"[{zaman}] [{seviye}] {mesaj}"
        try:
            with open(self.log_dosyasi, "a", encoding="utf-8") as f:
                f.write(satir + "\n")
        except Exception:
            pass

    def islem_ekle(self, ayarlar: dict, tur: str, ozet: str) -> None:
        zaman = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        kayit = {"zaman": zaman, "tur": tur, "ozet": ozet}
        gecmis = ayarlar.get("gecmis", [])
        gecmis.append(kayit)
        ayarlar["gecmis"] = gecmis[-50:]
        self.kaydet(ayarlar)
        self.log_yaz(tur, ozet)


class GelismisOrbsMotoru:
    def __init__(self, panel: "CheatBloxGelistirilmisPanel"):
        self.panel = panel

    def basliklar(self) -> dict:
        return {
            "Authorization": self.panel.token,
            "Content-Type": "application/json",
            "Accept": "*/*",
            "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
            "User-Agent": Yapilandirma.USER_AGENT,
            "X-Discord-Locale": "tr",
            "X-Debug-Options": "bugReporterEnabled",
        }

    def _token_var_mi(self) -> bool:
        if not self.panel.token:
            print("[HATA] Once [1] ile Discord token girmelisin.")
            return False
        return True

    async def gorevleri_cek(self) -> list:
        if not self._token_var_mi():
            return []

        url = f"{Yapilandirma.TEMEL_URL}/quests/@me"
        try:
            async with aiohttp.ClientSession() as oturum:
                async with oturum.get(url, headers=self.basliklar()) as resp:
                    metin = await resp.text()
                    print(f"HTTP Durum Kodu : {resp.status}")
                    if resp.status != 200:
                        print(f"Sunucu Yaniti   : {metin}")
                        self.panel.kayit_yoneticisi.log_yaz(
                            "ORBS_LISTE_HATA", f"kod={resp.status} | {metin[:200]}"
                        )
                        return []

                    veri = json.loads(metin)
                    gorevler = veri.get("quests", [])
                    if not isinstance(gorevler, list):
                        print("[UYARI] Gorev listesi beklenen formatta degil.")
                        return []
                    return gorevler
        except Exception as exc:
            print(f"[HATA] Gorevler cekilirken sorun olustu: {exc}")
            return []

    def gorev_ozeti_yazdir(self, gorev: dict, index: int | None = None) -> None:
        gid = gorev.get("id", "Bilinmiyor")
        cfg = gorev.get("config", {})
        mesajlar = cfg.get("messages", {})
        ad = mesajlar.get("quest_name", "Isimsiz Gorev")
        baslangic = cfg.get("starts_at", "-")
        bitis = cfg.get("expires_at", "-")
        oduller = cfg.get("rewards_config", {}).get("rewards", [])
        gorev_turleri = list(cfg.get("task_config", {}).get("tasks", {}).keys())

        durum = gorev.get("user_status", {}) or {}
        katilim = durum.get("enrolled_at")
        tamam = durum.get("completed_at")
        ilerleme = durum.get("progress", {})

        baslik = f"[{index}] " if index is not None else ""
        print(f"{baslik}Gorev Adi  : {ad}")
        print(f"    Quest ID   : {gid}")
        print(f"    Gorev Tipi : {', '.join(gorev_turleri) if gorev_turleri else '-'}")
        print(f"    Baslangic  : {baslangic}")
        print(f"    Bitis      : {bitis}")
        print(
            f"    Katilim    : {'Evet (' + str(katilim) + ')' if katilim else 'Hayir'}"
        )
        print(
            f"    Tamamlandi : {'Evet (' + str(tamam) + ')' if tamam else 'Hayir'}"
        )
        if ilerleme:
            print(f"    Ilerleme   : {json.dumps(ilerleme, ensure_ascii=False)}")
        if oduller:
            print(f"    Oduller    : {json.dumps(oduller, ensure_ascii=False)}")
        print("--------------------------------------------------------")

    async def gorevleri_listele(self) -> None:
        gorevler = await self.gorevleri_cek()
        if not gorevler:
            print("Aktif Orbs / Quest gorevi bulunamadi.")
            return

        print("\n========================================================")
        print(f"BULUNAN GOREV SAYISI: {len(gorevler)}")
        print("========================================================")
        for idx, g in enumerate(gorevler, start=1):
            self.gorev_ozeti_yazdir(g, idx)

        self.panel.kayit_yoneticisi.islem_ekle(
            self.panel.ayarlar, "ORBS_LISTE", f"{len(gorevler)} gorev listelendi"
        )

    async def tek_gorev_durumu(self, gorev_id: str) -> None:
        gorevler = await self.gorevleri_cek()
        for g in gorevler:
            if str(g.get("id")) == str(gorev_id).strip():
                print("\n--- GOREV DETAYI ---")
                self.gorev_ozeti_yazdir(g)
                self.panel.ayarlar["son_gorev_id"] = str(gorev_id).strip()
                self.panel.kayit_yoneticisi.kaydet(self.panel.ayarlar)
                return
        print(f"[BILGI] '{gorev_id}' ID'li gorev @me listesinde gorunmedi.")

    async def orbs_katil(
        self,
        gorev_id: str,
        konum: str = Yapilandirma.VARSAYILAN_KONUM,
        sessiz: bool = False,
    ) -> tuple[bool, int, str]:
        if not self._token_var_mi():
            return False, 0, "Token eksik"

        gorev_id = gorev_id.strip()
        konum = (konum or Yapilandirma.VARSAYILAN_KONUM).strip()
        if not gorev_id:
            print("[HATA] Gorev ID bos olamaz.")
            return False, 0, "Gorev ID bos"

        url = f"{Yapilandirma.TEMEL_URL}/quests/{gorev_id}/enroll"
        govde = {
            "location": konum,
            "is_targeted": False,
            "metadata_raw": None,
            "metadata_sealed": None,
            "mission_id": None,
        }

        if not sessiz:
            print(f"Istek Gonderiliyor -> POST {url}")
            print(f"Konum (Location)   -> {konum}")

        try:
            async with aiohttp.ClientSession() as oturum:
                async with oturum.post(
                    url, headers=self.basliklar(), json=govde
                ) as resp:
                    yanit = await resp.text()
                    kod = resp.status
                    if not sessiz:
                        print(f"HTTP Durum Kodu    : {kod}")
                        print(f"Sunucu Yaniti      : {yanit}")

                    basarili = kod in (200, 201, 204)
                    if basarili:
                        if not sessiz:
                            print("[OK] Goreve katilim basarili!")
                        self.panel.ayarlar["son_gorev_id"] = gorev_id
                        self.panel.ayarlar["son_konum"] = konum
                        self.panel.kayit_yoneticisi.islem_ekle(
                            self.panel.ayarlar,
                            "ORBS_KATIL_OK",
                            f"ID={gorev_id} | konum={konum} | kod={kod}",
                        )
                    else:
                        if not sessiz:
                            print(
                                "[UYARI] Katilim reddedildi; farkli konum dene veya gorev uygunlugunu kontrol et."
                            )
                        self.panel.kayit_yoneticisi.islem_ekle(
                            self.panel.ayarlar,
                            "ORBS_KATIL_HATA",
                            f"ID={gorev_id} | konum={konum} | kod={kod} | yanit={yanit[:120]}",
                        )
                    return basarili, kod, yanit
        except Exception as exc:
            if not sessiz:
                print(f"[HATA] Katilim istegi basarisiz: {exc}")
            return False, 0, str(exc)

    async def tum_konumlari_dene(self, gorev_id: str, ilk_basarida_dur: bool = True) -> None:
        if not self._token_var_mi():
            return

        print(f"\n=== '{gorev_id}' ICIN COKLU KONUM DENEMESI BASLADI ===")
        for idx, konum in enumerate(Yapilandirma.KONUM_ADAYLARI, start=1):
            print(f"\n[{idx}/{len(Yapilandirma.KONUM_ADAYLARI)}] Konum: {konum}")
            basarili, kod, yanit = await self.orbs_katil(gorev_id, konum, sessiz=False)
            if basarili and ilk_basarida_dur:
                print(f"\n[OK] Basarili konum bulundu: '{konum}' (HTTP {kod})")
                return
            await asyncio.sleep(0.8)
        print("\n[BILGI] Konum denemeleri tamamlandi.")

    async def tum_aktif_gorevlere_katil(
        self, konum: str = Yapilandirma.VARSAYILAN_KONUM
    ) -> None:
        gorevler = await self.gorevleri_cek()
        if not gorevler:
            print("Katilinacak aktif gorev bulunamadi.")
            return

        katilinacaklar = []
        for g in gorevler:
            durum = g.get("user_status", {}) or {}
            if not durum.get("enrolled_at") and not durum.get("completed_at"):
                katilinacaklar.append(g)

        if not katilinacaklar:
            print("[BILGI] Listelenen gorevlerin tamamina zaten katilinmis veya tamamlanmis.")
            return

        print(f"\n{len(katilinacaklar)} adet katilinmamis gorev bulundu. Baslaniyor...")
        for g in katilinacaklar:
            gid = g.get("id")
            ad = g.get("config", {}).get("messages", {}).get("quest_name", "Isimsiz")
            print(f"\n-> Gorev: {ad} ({gid})")
            await self.orbs_katil(gid, konum, sessiz=False)
            await asyncio.sleep(1.0)

    async def video_ilerleme_gonder(self, gorev_id: str, saniye: float) -> tuple[bool, int, str]:
        if not self._token_var_mi():
            return False, 0, "Token eksik"

        url = f"{Yapilandirma.TEMEL_URL}/quests/{gorev_id.strip()}/video-progress"
        govde = {"timestamp": float(saniye)}

        try:
            async with aiohttp.ClientSession() as oturum:
                async with oturum.post(
                    url, headers=self.basliklar(), json=govde
                ) as resp:
                    yanit = await resp.text()
                    kod = resp.status
                    print(f"HTTP Durum Kodu : {kod}")
                    print(f"Zaman Damgasi   : {saniye:.2f}s")
                    print(f"Sunucu Yaniti   : {yanit}")

                    ok = kod in (200, 201, 204)
                    self.panel.kayit_yoneticisi.islem_ekle(
                        self.panel.ayarlar,
                        "ORBS_ILERLEME",
                        f"ID={gorev_id} | sn={saniye:.2f} | kod={kod}",
                    )
                    return ok, kod, yanit
        except Exception as exc:
            print(f"[HATA] Ilerleme gonderilemedi: {exc}")
            return False, 0, str(exc)

    async def otomatik_ilerleme_dongusu(
        self,
        gorev_id: str,
        baslangic_sn: float,
        adim_sn: float,
        bekleme_sn: float,
        tekrar: int,
    ) -> None:
        if not self._token_var_mi():
            return

        anlik = float(baslangic_sn)
        print(
            f"\n=== OTOMATIK ILERLEME BASLADI | Gorev: {gorev_id} | Tekrar: {tekrar} ==="
        )
        print("(Durdurmak icin Ctrl+C basabilirsin)")

        try:
            for tur in range(1, tekrar + 1):
                print(f"\n--- Adim {tur}/{tekrar} ---")
                _, kod, _ = await self.video_ilerleme_gonder(gorev_id, anlik)
                anlik += float(adim_sn)
                if tur < tekrar:
                    if kod == 429:
                        ek_bekleme = max(float(bekleme_sn), 10.0)
                        print(f"[UYARI] Rate limit (429) algilandi, {ek_bekleme}s bekleniyor...")
                        await asyncio.sleep(ek_bekleme)
                    else:
                        await asyncio.sleep(max(0.5, float(bekleme_sn)))
        except asyncio.CancelledError:
            print("\n[BILGI] Otomatik ilerleme iptal edildi.")
        print("\n=== OTOMATIK ILERLEME TAMAMLANDI ===")


class SunucuYoneticisi:
    def __init__(self, panel: "CheatBloxGelistirilmisPanel"):
        self.panel = panel

    def hazir_mi(self) -> bool:
        return bool(self.panel.client and self.panel.client.is_ready())

    def sunuculari_listele(self) -> None:
        if not self.hazir_mi():
            print("[HATA] Once [1] ile hesaba baglan.")
            return

        sunucular = list(self.panel.client.guilds)
        if not sunucular:
            print("Bagli hesapta sunucu bulunamadi.")
            return

        print("\n========================================================")
        print(f"BAGLI SUNUCULAR ({len(sunucular)})")
        print("========================================================")
        for i, g in enumerate(sunucular, start=1):
            print(
                f"[{i}] {g.name} | ID: {g.id} | "
                f"Metin: {len(g.text_channels)} | Ses: {len(g.voice_channels)}"
            )
        print("========================================================")

    async def metin_kanallarini_klonla(self, kaynak_id: int, hedef_id: int) -> None:
        if not self.hazir_mi():
            print("[HATA] Once [1] ile hesaba baglan.")
            return

        kaynak = self.panel.client.get_guild(kaynak_id)
        hedef = self.panel.client.get_guild(hedef_id)
        if not kaynak:
            print(f"[HATA] Kaynak sunucu bulunamadi: {kaynak_id}")
            return
        if not hedef:
            print(f"[HATA] Hedef sunucu bulunamadi: {hedef_id}")
            return

        print(f"'{kaynak.name}' -> '{hedef.name}' metin kanallari kopyalaniyor...")
        for kanal in kaynak.text_channels:
            try:
                await hedef.create_text_channel(name=kanal.name, topic=kanal.topic)
                print(f"[OK] Olusturuldu: #{kanal.name}")
                await asyncio.sleep(0.35)
            except Exception as exc:
                print(f"[HATA] #{kanal.name}: {exc}")


class CheatBloxGelistirilmisPanel:
    def __init__(self):
        self.kayit_yoneticisi = KayitVeLogYoneticisi()
        self.ayarlar = self.kayit_yoneticisi.yukle()
        self.token = self.ayarlar.get("token", "")
        self.client = None
        self.orbs = GelismisOrbsMotoru(self)
        self.sunucu = SunucuYoneticisi(self)

    def temizle(self) -> None:
        print("\033[2J\033[H", end="")

    def bekle(self, mesaj: str = "\nDevam etmek icin Enter'a basin...") -> None:
        try:
            input(mesaj)
        except EOFError:
            pass

    def hesap_durumu(self) -> str:
        if self.client and self.client.is_ready() and self.client.user:
            return f"BAGLI ({self.client.user} / {self.client.user.id})"
        if self.token:
            return "TOKEN KAYITLI (BAGLANTI BEKLIYOR)"
        return "BAGLI DEGIL"

    def menu_yazdir(self) -> None:
        self.temizle()
        son_gid = self.ayarlar.get("son_gorev_id") or "-"
        son_loc = self.ayarlar.get("son_konum") or Yapilandirma.VARSAYILAN_KONUM
        print("========================================================")
        print("      CHEAT BLOX // GELISTIRILMIS TURKCE ORBS PANEL      ")
        print("========================================================")
        print(f"Hesap Durumu   : {self.hesap_durumu()}")
        print(f"Son Gorev ID   : {son_gid}")
        print(f"Son Konum      : {son_loc}")
        print("--------------------------------------------------------")
        print(" [1] Discord Token Gir / Kaydet ve Baglan")
        print(" [2] Orbs / Quest Gorevine Katil (Tek Konum)")
        print(" [3] Aktif Orbs / Quest Gorevlerini Listele")
        print(" [4] Gorev Ilerlemesi Gonder (Tekli / Otomatik)")
        print(" [5] Tum Konum Adaylarini Sirayla Dene (Auto-Location)")
        print(" [6] Katilinmamis Tum Aktif Gorevlere Toplu Katil")
        print(" [7] Belirli Bir Gorevin Detayli Durumunu Sorgula")
        print(" [8] Bagli Sunuculari Listele & Metin Kanali Klonla")
        print(" [9] Islem Gecmisini ve Log Dosyasini Goruntule")
        print(" [A] Kayitli Token ve Ayarlari Sifirla")
        print(" [0] Cikis")
        print("========================================================")

    async def hesaba_baglan(self) -> None:
        if not self.token:
            print("[HATA] Gecerli bir token girilmedi.")
            return

        if self.client:
            try:
                await self.client.close()
            except Exception:
                pass

        intents = discord.Intents.default()
        self.client = discord.Client(intents=intents)

        @self.client.event
        async def on_ready():
            print(f"\n[OK] Baglanti hazir: {self.client.user} ({self.client.user.id})")

        asyncio.create_task(self.client.start(self.token))

        for _ in range(16):
            if self.client.is_ready():
                self.kayit_yoneticisi.islem_ekle(
                    self.ayarlar, "GIRIS", f"Baglanildi: {self.client.user}"
                )
                return
            await asyncio.sleep(0.5)

        print("[BILGI] Baglanti arka planda devam ediyor...")

    def gecmis_ve_log_goster(self) -> None:
        gecmis = self.ayarlar.get("gecmis", [])
        print("\n========================================================")
        print("SON ISLEMLER")
        print("========================================================")
        if not gecmis:
            print("Kayitli islem bulunamadi.")
        else:
            for item in gecmis[-15:]:
                print(f"[{item.get('zaman')}] [{item.get('tur')}] {item.get('ozet')}")

        if os.path.exists(Yapilandirma.LOG_DOSYASI):
            print(f"\nLog dosyasi mevcut: {Yapilandirma.LOG_DOSYASI}")

    async def calistir(self) -> None:
        if self.token:
            print("[BILGI] Kayitli token bulundu, baglaniliyor...")
            await self.hesaba_baglan()
            await asyncio.sleep(1)

        while True:
            self.menu_yazdir()
            try:
                secim = input("Seciminiz: ").strip().upper()
            except EOFError:
                break

            varsayilan_id = self.ayarlar.get("son_gorev_id", "")
            varsayilan_loc = self.ayarlar.get(
                "son_konum", Yapilandirma.VARSAYILAN_KONUM
            )

            if secim == "1":
                yeni_token = input("Discord Token girin: ").strip()
                if yeni_token:
                    self.token = yeni_token
                    self.ayarlar["token"] = yeni_token
                    self.kayit_yoneticisi.kaydet(self.ayarlar)
                    await self.hesaba_baglan()
                else:
                    print("[HATA] Token bos olamaz.")
                self.bekle()

            elif secim == "2":
                prompt_id = (
                    f"Gorev (Quest) ID [{varsayilan_id}]: "
                    if varsayilan_id
                    else "Gorev (Quest) ID: "
                )
                gid = input(prompt_id).strip() or varsayilan_id
                konum = (
                    input(f"Konum / Location [{varsayilan_loc}]: ").strip()
                    or varsayilan_loc
                )
                await self.orbs.orbs_katil(gid, konum, sessiz=False)
                self.bekle()

            elif secim == "3":
                await self.orbs.gorevleri_listele()
                self.bekle()

            elif secim == "4":
                prompt_id = (
                    f"Gorev (Quest) ID [{varsayilan_id}]: "
                    if varsayilan_id
                    else "Gorev (Quest) ID: "
                )
                gid = input(prompt_id).strip() or varsayilan_id
                if not gid:
                    print("[HATA] Gorev ID gerekli.")
                    self.bekle()
                    continue

                mod = input("Mod -> [1] Tekli Gonderim | [2] Otomatik Dongu: ").strip()
                if mod == "2":
                    try:
                        bas = float(input("Baslangic sn [0]: ").strip() or "0")
                        adim = float(input("Artis sn [10]: ").strip() or "10")
                        bekle = float(input("Adim arasi bekleme sn [6]: ").strip() or "6")
                        tekrar = int(input("Tekrar sayisi [5]: ").strip() or "5")
                        await self.orbs.otomatik_ilerleme_dongusu(
                            gid, bas, adim, bekle, tekrar
                        )
                    except ValueError:
                        print("[HATA] Gecerli sayilar gir.")
                else:
                    try:
                        sn = float(input("Zaman damgasi (sn, ornek 30.0): ").strip())
                        await self.orbs.video_ilerleme_gonder(gid, sn)
                    except ValueError:
                        print("[HATA] Gecerli bir sayi gir.")
                self.bekle()

            elif secim == "5":
                prompt_id = (
                    f"Gorev (Quest) ID [{varsayilan_id}]: "
                    if varsayilan_id
                    else "Gorev (Quest) ID: "
                )
                gid = input(prompt_id).strip() or varsayilan_id
                if gid:
                    await self.orbs.tum_konumlari_dene(gid, ilk_basarida_dur=True)
                else:
                    print("[HATA] Gorev ID bos olamaz.")
                self.bekle()

            elif secim == "6":
                konum = (
                    input(f"Kullanilacak Konum [{varsayilan_loc}]: ").strip()
                    or varsayilan_loc
                )
                await self.orbs.tum_aktif_gorevlere_katil(konum)
                self.bekle()

            elif secim == "7":
                prompt_id = (
                    f"Sorgulanacak Gorev ID [{varsayilan_id}]: "
                    if varsayilan_id
                    else "Sorgulanacak Gorev ID: "
                )
                gid = input(prompt_id).strip() or varsayilan_id
                if gid:
                    await self.orbs.tek_gorev_durumu(gid)
                else:
                    print("[HATA] Gorev ID bos olamaz.")
                self.bekle()

            elif secim == "8":
                self.sunucu.sunuculari_listele()
                islem = input("\nKanal klonlamak ister misin? (e/h): ").strip().lower()
                if islem == "e":
                    try:
                        k_id = int(input("Kaynak Sunucu ID: ").strip())
                        h_id = int(input("Hedef Sunucu ID: ").strip())
                        await self.sunucu.metin_kanallarini_klonla(k_id, h_id)
                    except ValueError:
                        print("[HATA] Sunucu ID'leri sayisal olmalidir.")
                self.bekle()

            elif secim == "9":
                self.gecmis_ve_log_goster()
                self.bekle()

            elif secim == "A":
                onay = (
                    input("Tum kayitli ayar ve token silinsin mi? (e/h): ")
                    .strip()
                    .lower()
                )
                if onay == "e":
                    self.token = ""
                    self.ayarlar = self.kayit_yoneticisi.varsayilan_ayarlar()
                    self.kayit_yoneticisi.kaydet(self.ayarlar)
                    print("[OK] Ayarlar sifirlandi.")
                else:
                    print("Iptal edildi.")
                self.bekle()

            elif secim == "0":
                if self.client:
                    try:
                        await self.client.close()
                    except Exception:
                        pass
                print("Cikis yapiliyor...")
                break

            else:
                print("[HATA] Gecersiz secim.")
                await asyncio.sleep(0.8)


def surum_kontrolu() -> None:
    if sys.version_info < (3, 8):
        print("[HATA] Python 3.8 veya ustu gereklidir.")
        sys.exit(1)


if __name__ == "__main__":
    surum_kontrolu()
    try:
        asyncio.run(CheatBloxGelistirilmisPanel().calistir())
    except KeyboardInterrupt:
        print("\nProgram sonlandirildi.")
        sys.exit(0)
