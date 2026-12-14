#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHEAT BLOX FREE TOOLS
Self-Bot (Sunucu Kopyalama) | Orbs Kasma | Hesap Aktif Gösterme
"""

import asyncio
import base64
import json
import os
import sys
import time
from pathlib import Path

try:
    import aiohttp
except ImportError:
    print("[!] aiohttp eksik. Kur: pip install aiohttp")
    sys.exit(1)

try:
    import discord_self_quest
    from discord_self_quest import QuestClient
    ORBS_OK = True
except ImportError:
    ORBS_OK = False
    print("[!] discord-self-quest eksik. Kur: pip install discord-self-quest")

API = "https://discord.com/api/v10"
TOKEN_FILE = Path.home() / ".cheat_blox_token"


def animasyon():
    os.system("cls" if os.name == "nt" else "clear")
    print("\033[95m" + "=" * 55 + "\033[0m")
    print("\033[95m  CHEAT BLOX FREE TOOLS  \033[0m")
    print("\033[95m" + "=" * 55 + "\033[0m")
    print()
    for satir in [
        "Sistem baslatiliyor...",
        "Token dogrulaniyor...",
        "Moduller yukleniyor...",
        "Self-Bot hazir.",
        "Orbs motoru hazir.",
        "Aktif tutma servisi hazir.",
    ]:
        print(f"\033[92m[+]\033[0m {satir}")
        time.sleep(0.25)
    print()


def token_kaydet(token: str):
    TOKEN_FILE.write_text(token)
    try:
        os.chmod(TOKEN_FILE, 0o600)
    except Exception:
        pass


def token_oku():
    if TOKEN_FILE.exists():
        return TOKEN_FILE.read_text().strip()
    return None


def token_sil():
    if TOKEN_FILE.exists():
        TOKEN_FILE.unlink()


class SelfBot:
    def __init__(self, token: str):
        self.token = token
        self.headers = {
            "Authorization": token,
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }
        self.session = None

    async def baslat(self):
        self.session = aiohttp.ClientSession(headers=self.headers)
        r = await self.session.get(f"{API}/users/@me")
        if r.status != 200:
            raise Exception(f"Token gecersiz: HTTP {r.status}")
        data = await r.json()
        print(f"\033[92m[+]\033[0m Giris yapildi: {data.get('username')}")
        return data

    async def kapat(self):
        if self.session:
            await self.session.close()

    # ---------- YARDIMCI: TÜM KANALLARI SİL ----------
    async def tum_kanallari_sil(self, guild_id: str):
        r = await self.session.get(f"{API}/guilds/{guild_id}/channels")
        if r.status != 200:
            print(f"\033[91m[-]\033[0m Kanallar alinamadi: HTTP {r.status}")
            return
        kanallar = await r.json()
        for kanal in kanallar:
            r2 = await self.session.delete(f"{API}/channels/{kanal['id']}")
            if r2.status in (200, 204):
                print(f"\033[92m[+]\033[0m Silindi: {kanal.get('name', kanal['id'])}")
            await asyncio.sleep(0.5)

    # ---------- YARDIMCI: EMOJİLERİ KOPYALA ----------
    async def emojileri_kopyala(self, kaynak_id: str, hedef_id: str):
        r = await self.session.get(f"{API}/guilds/{kaynak_id}/emojis")
        if r.status != 200:
            print(f"\033[91m[-]\033[0m Emojiler alinamadi: HTTP {r.status}")
            return
        emojiler = await r.json()
        if not emojiler:
            print("\033[93m[!]\033[0m Kaynak sunucuda emoji yok.")
            return
        for emoji in emojiler:
            r2 = await self.session.get(f"https://cdn.discordapp.com/emojis/{emoji['id']}.png")
            if r2.status != 200:
                continue
            img = await r2.read()
            b64 = base64.b64encode(img).decode()
            payload = {
                "name": emoji["name"],
                "image": f"data:image/png;base64,{b64}",
            }
            r3 = await self.session.post(f"{API}/guilds/{hedef_id}/emojis", json=payload)
            if r3.status in (200, 201):
                print(f"\033[92m[+]\033[0m Emoji: {emoji['name']}")
            else:
                print(f"\033[91m[-]\033[0m Emoji kopyalanamadi: {emoji['name']}")
            await asyncio.sleep(0.8)

    # ---------- SUNUCU KOPYALAMA ----------
    async def sunucu_kopyala(self, kaynak_id: str, hedef_id: str):
        print(f"\n\033[96m[*]\033[0m Kaynak sunucu okunuyor: {kaynak_id}")
        r = await self.session.get(f"{API}/guilds/{kaynak_id}")
        if r.status != 200:
            print(f"\033[91m[-]\033[0m Kaynak sunucuya erisilemedi: HTTP {r.status}")
            return False
        kaynak = await r.json()
        print(f"\033[92m[+]\033[0m Kaynak: {kaynak.get('name')}")

        print(f"\033[96m[*]\033[0m Hedef sunucu kontrol ediliyor: {hedef_id}")
        r = await self.session.get(f"{API}/guilds/{hedef_id}")
        if r.status != 200:
            print(f"\033[91m[-]\033[0m Hedef sunucuya erisilemedi: HTTP {r.status}")
            return False
        hedef = await r.json()
        print(f"\033[92m[+]\033[0m Hedef: {hedef.get('name')}")

        # 1. HEDEF SUNUCUDAKİ TÜM KANALLARI SİL
        print("\n\033[96m[*]\033[0m Hedef sunucudaki eski kanallar siliniyor...")
        await self.tum_kanallari_sil(hedef_id)
        print("\033[92m[+]\033[0m Eski kanallar silindi.")

        # 2. KAYNAK KANALLARI AL
        r = await self.session.get(f"{API}/guilds/{kaynak_id}/channels")
        if r.status != 200:
            print(f"\033[91m[-]\033[0m Kanallar alinamadi: HTTP {r.status}")
            return False
        kanallar = await r.json()

        kategoriler = [k for k in kanallar if k["type"] == 4]
        kategoriler.sort(key=lambda x: x.get("position", 0))

        # 3. KATEGORİLERİ OLUŞTUR
        kategori_map = {}
        for kat in kategoriler:
            payload = {
                "name": kat["name"],
                "type": 4,
                "position": kat.get("position", 0),
            }
            r = await self.session.post(f"{API}/guilds/{hedef_id}/channels", json=payload)
            if r.status in (200, 201):
                yeni = await r.json()
                kategori_map[kat["id"]] = yeni["id"]
                print(f"\033[92m[+]\033[0m Kategori: {kat['name']}")
            else:
                print(f"\033[91m[-]\033[0m Kategori olusturulamadi: {kat['name']}")
            await asyncio.sleep(0.6)

        # 4. KANALLARI OLUŞTUR
        for kanal in kanallar:
            if kanal["type"] == 4:
                continue
            payload = {
                "name": kanal["name"],
                "type": kanal["type"],
                "position": kanal.get("position", 0),
            }
            if kanal.get("parent_id") and kanal["parent_id"] in kategori_map:
                payload["parent_id"] = kategori_map[kanal["parent_id"]]
            if kanal.get("topic"):
                payload["topic"] = kanal["topic"]
            if kanal.get("nsfw"):
                payload["nsfw"] = kanal["nsfw"]
            if kanal["type"] == 2 and kanal.get("bitrate"):
                payload["bitrate"] = kanal["bitrate"]
            if kanal["type"] == 2 and kanal.get("user_limit"):
                payload["user_limit"] = kanal["user_limit"]

            r = await self.session.post(f"{API}/guilds/{hedef_id}/channels", json=payload)
            if r.status in (200, 201):
                print(f"\033[92m[+]\033[0m Kanal: {kanal['name']}")
            else:
                print(f"\033[91m[-]\033[0m Kanal olusturulamadi: {kanal['name']}")
            await asyncio.sleep(0.6)

        # 5. EMOJİLERİ KOPYALA
        print("\n\033[96m[*]\033[0m Emojiler kopyalaniyor...")
        await self.emojileri_kopyala(kaynak_id, hedef_id)

        print("\n\033[92m[+]\033[0m Sunucu kopyalama tamamlandi.\033[0m")
        return True

    # ---------- ORBS KASMA ----------
    async def orbs_kasma(self):
        if not ORBS_OK:
            print("\033[91m[-]\033[0m discord-self-quest kurulu degil.\033[0m")
            print("\033[93m[!]\033[0m Kur: pip install discord-self-quest\033[0m")
            return

        print("\n\033[96m[*]\033[0m Orbs gorevleri baslatiliyor...")
        print("\033[93m[!]\033[0m Bu islem birkac dakika surebilir.\033[0m")

        def on_progress(quest, current, target, percent):
            print(f"\033[96m[*]\033[0m [{quest.name}] {current:.0f}/{target:.0f}s (%{percent}%)")

        try:
            with QuestClient(token=self.token) as client:
                user = client.login()
                print(f"\033[92m[+]\033[0m Giris: {user.tag}")

                quests = client.get_active_quests()
                print(f"\033[92m[+]\033[0m {len(quests)} aktif gorev bulundu.")

                for q in quests:
                    print(f"\033[96m[*]\033[0m Gorev: {q.name} | Durum: {q.percentage}%")

                completed = client.complete_all(on_progress=on_progress, verbose=False)
                print(f"\n\033[92m[+]\033[0m {len(completed)} gorev tamamlandi.\033[0m")
                print("\033[93m[!]\033[0m Odulleri Discord arayuzunden manuel alman gerekebilir.\033[0m")
        except Exception as e:
            print(f"\033[91m[-]\033[0m Orbs hatasi: {e}\033[0m")

    # ---------- HESAP AKTİF GÖSTERME ----------
    async def hesap_aktif(self, sure_saniye: int = 3600):
        print(f"\n\033[96m[*]\033[0m Hesap {sure_saniye} saniye aktif tutulacak...")

        r = await self.session.get(f"{API}/gateway")
        if r.status != 200:
            print(f"\033[91m[-]\033[0m Gateway alinamadi: HTTP {r.status}")
            return
        gw = (await r.json()).get("url")
        if not gw:
            print("\033[91m[-]\033[0m Gateway URL yok.")
            return

        import websockets
        ws_url = f"{gw}?v=10&encoding=json"
        try:
            async with websockets.connect(ws_url) as ws:
                hello = json.loads(await ws.recv())
                heartbeat = hello.get("d", {}).get("heartbeat_interval", 41250) / 1000

                identify = {
                    "op": 2,
                    "d": {
                        "token": self.token,
                        "properties": {"$os": "Windows", "$browser": "Chrome", "$device": "PC"},
                        "compress": False,
                    },
                }
                await ws.send(json.dumps(identify))
                print("\033[92m[+]\033[0m Gateway baglantisi kuruldu. Hesap aktif.")

                baslangic = time.time()
                while time.time() - baslangic < sure_saniye:
                    try:
                        await asyncio.wait_for(ws.recv(), timeout=heartbeat)
                    except asyncio.TimeoutError:
                        await ws.send(json.dumps({"op": 1, "d": None}))
                print("\033[92m[+]\033[0m Aktif tutma suresi doldu.")
        except Exception as e:
            print(f"\033[91m[-]\033[0m Gateway hatasi: {e}")


async def main():
    animasyon()

    token = token_oku()
    if token:
        print(f"\033[92m[+]\033[0m Kayitli token bulundu.")
        secim = input("\033[93m[?]\033[0m Kayitli token kullanilsin mi? (e/h): ").strip().lower()
        if secim != "e":
            token = None

    if not token:
        token = input("\033[93m[?]\033[0m Discord token gir: ").strip()
        if not token:
            print("\033[91m[-]\033[0m Token bos olamaz.\033[0m")
            return
        token_kaydet(token)
        print("\033[92m[+]\033[0m Token kaydedildi. Bir daha sormayacak.")

    bot = SelfBot(token)
    try:
        await bot.baslat()
    except Exception as e:
        print(f"\033[91m[-]\033[0m {e}\033[0m")
        token_sil()
        await bot.kapat()
        return

    while True:
        print("\n\033[95m" + "=" * 45 + "\033[0m")
        print("\033[95m  CHEAT BLOX FREE TOOLS - MENU\033[0m")
        print("\033[95m" + "=" * 45 + "\033[0m")
        print("  \033[92m[1]\033[0m Self-Bot (Sunucu Kopyalama)")
        print("  \033[92m[2]\033[0m Orbs Kasma")
        print("  \033[92m[3]\033[0m Hesap Aktif Gosterme")
        print("  \033[92m[4]\033[0m Token'i Kaldir")
        print("  \033[92m[0]\033[0m Cikis")
        print()

        secim = input("\033[93m[?]\033[0m Secim: ").strip()

        if secim == "1":
            kaynak = input("\033[93m[?]\033[0m Kaynak sunucu ID: ").strip()
            hedef = input("\033[93m[?]\033[0m Hedef sunucu ID (yetkili oldugun): ").strip()
            if kaynak and hedef:
                await bot.sunucu_kopyala(kaynak, hedef)
        elif secim == "2":
            await bot.orbs_kasma()
        elif secim == "3":
            sure = input("\033[93m[?]\033[0m Sure (saniye, varsayilan 3600): ").strip()
            sure = int(sure) if sure.isdigit() else 3600
            await bot.hesap_aktif(sure)
        elif secim == "4":
            token_sil()
            print("\033[92m[+]\033[0m Token kaldirildi.\033[0m")
            break
        elif secim == "0":
            break
        else:
            print("\033[91m[-]\033[0m Gecersiz secim.\033[0m")

    await bot.kapat()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\033[93m[!]\033[0m Cikiliyor...\033[0m")
