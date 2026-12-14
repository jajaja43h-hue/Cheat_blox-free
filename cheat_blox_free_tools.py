#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHEAT BLOX FREE TOOLS
Self-Bot (Sunucu Kopyalama) | Orbs Kasma | Hesap Aktif | Oyun Rozet
"""

import asyncio
import base64
import json
import os
import random
import sys
import time
from pathlib import Path

try:
    import aiohttp
except ImportError:
    print("[!] aiohttp eksik. Kur: pip install aiohttp")
    sys.exit(1)

try:
    from discord_self_quest import QuestClient
    ORBS_OK = True
except ImportError:
    ORBS_OK = False
    print("[!] discord-self-quest eksik. Kur: pip install discord-self-quest")

API = "https://discord.com/api/v10"
TOKEN_FILE = Path.home() / ".cheat_blox_token"

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]


def animasyon():
    os.system("cls" if os.name == "nt" else "clear")
    print("\033[95m" + "=" * 55 + "\033[0m")
    print("\033[95m  CHEAT BLOX FREE TOOLS  \033[0m")
    print("\033[95m" + "=" * 55 + "\033[0m")
    print()
    for satir in [
        "Sistem baslatiliyor...",
        "Token dogrulaniyor...",
        "Rate limit korumasi aktif...",
        "Self-Bot hazir.",
        "Orbs motoru hazir.",
        "Aktif tutma servisi hazir.",
    ]:
        print(f"\033[92m[+]\033[0m {satir}")
        time.sleep(0.2)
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
        self.session = None
        self.rate_limit_until = 0

    def _headers(self):
        return {
            "Authorization": self.token,
            "Content-Type": "application/json",
            "User-Agent": random.choice(USER_AGENTS),
            "X-Super-Properties": base64.b64encode(json.dumps({
                "os": "Windows",
                "browser": "Chrome",
                "device": "",
                "system_locale": "tr-TR",
                "browser_user_agent": random.choice(USER_AGENTS),
                "browser_version": "120.0.0.0",
                "os_version": "10",
                "release_channel": "stable",
                "client_build_number": random.randint(250000, 260000),
            }).encode()).decode(),
        }

    async def _request(self, method, url, **kwargs):
        now = time.time()
        if now < self.rate_limit_until:
            wait = self.rate_limit_until - now
            print(f"\033[93m[!]\033[0m Rate limit, {wait:.1f}s bekleniyor...")
            await asyncio.sleep(wait)

        async with self.session.request(method, url, headers=self._headers(), **kwargs) as r:
            if r.status == 429:
                retry = float(r.headers.get("retry_after", 1))
                self.rate_limit_until = time.time() + retry + 0.5
                print(f"\033[93m[!]\033[0m 429 alindi, {retry:.1f}s bekleniyor...")
                await asyncio.sleep(retry + 0.5)
                return await self._request(method, url, **kwargs)
            return r

    async def baslat(self):
        self.session = aiohttp.ClientSession()
        r = await self._request("GET", f"{API}/users/@me")
        if r.status != 200:
            raise Exception(f"Token gecersiz: HTTP {r.status}")
        data = await r.json()
        print(f"\033[92m[+]\033[0m Giris yapildi: {data.get('username')}")
        return data

    async def kapat(self):
        if self.session:
            await self.session.close()

    async def tum_kanallari_sil(self, guild_id: str):
        r = await self._request("GET", f"{API}/guilds/{guild_id}/channels")
        if r.status != 200:
            print(f"\033[91m[-]\033[0m Kanallar alinamadi: HTTP {r.status}")
            return
        kanallar = await r.json()
        for kanal in kanallar:
            r2 = await self._request("DELETE", f"{API}/channels/{kanal['id']}")
            if r2.status in (200, 204):
                print(f"\033[92m[+]\033[0m Silindi: {kanal.get('name', kanal['id'])}")
            await asyncio.sleep(random.uniform(0.6, 1.2))

    async def emojileri_kopyala(self, kaynak_id: str, hedef_id: str):
        r = await self._request("GET", f"{API}/guilds/{kaynak_id}/emojis")
        if r.status != 200:
            return
        emojiler = await r.json()
        for emoji in emojiler:
            async with self.session.get(f"https://cdn.discordapp.com/emojis/{emoji['id']}.png") as r2:
                if r2.status != 200:
                    continue
                img = await r2.read()
            b64 = base64.b64encode(img).decode()
            payload = {"name": emoji["name"], "image": f"data:image/png;base64,{b64}"}
            r3 = await self._request("POST", f"{API}/guilds/{hedef_id}/emojis", json=payload)
            if r3.status in (200, 201):
                print(f"\033[92m[+]\033[0m Emoji: {emoji['name']}")
            await asyncio.sleep(random.uniform(0.8, 1.5))

    async def sunucu_kopyala(self, kaynak_id: str, hedef_id: str):
        print(f"\n\033[96m[*]\033[0m Kaynak sunucu okunuyor...")
        r = await self._request("GET", f"{API}/guilds/{kaynak_id}")
        if r.status != 200:
            print(f"\033[91m[-]\033[0m Kaynak sunucuya erisilemedi: HTTP {r.status}")
            return False
        kaynak = await r.json()
        print(f"\033[92m[+]\033[0m Kaynak: {kaynak.get('name')}")

        print(f"\033[96m[*]\033[0m Hedef sunucu kontrol ediliyor...")
        r = await self._request("GET", f"{API}/guilds/{hedef_id}")
        if r.status != 200:
            print(f"\033[91m[-]\033[0m Hedef sunucuya erisilemedi: HTTP {r.status}")
            return False
        hedef = await r.json()
        print(f"\033[92m[+]\033[0m Hedef: {hedef.get('name')}")

        print("\n\033[96m[*]\033[0m Hedef sunucudaki eski kanallar siliniyor...")
        await self.tum_kanallari_sil(hedef_id)

        r = await self._request("GET", f"{API}/guilds/{kaynak_id}/channels")
        if r.status != 200:
            return False
        kanallar = await r.json()

        kategoriler = [k for k in kanallar if k["type"] == 4]
        kategoriler.sort(key=lambda x: x.get("position", 0))

        kategori_map = {}
        for kat in kategoriler:
            payload = {"name": kat["name"], "type": 4, "position": kat.get("position", 0)}
            r = await self._request("POST", f"{API}/guilds/{hedef_id}/channels", json=payload)
            if r.status in (200, 201):
                yeni = await r.json()
                kategori_map[kat["id"]] = yeni["id"]
                print(f"\033[92m[+]\033[0m Kategori: {kat['name']}")
            await asyncio.sleep(random.uniform(0.6, 1.2))

        for kanal in kanallar:
            if kanal["type"] == 4:
                continue
            payload = {"name": kanal["name"], "type": kanal["type"], "position": kanal.get("position", 0)}
            if kanal.get("parent_id") and kanal["parent_id"] in kategori_map:
                payload["parent_id"] = kategori_map[kanal["parent_id"]]
            if kanal.get("topic"):
                payload["topic"] = kanal["topic"]
            if kanal.get("nsfw"):
                payload["nsfw"] = kanal["nsfw"]
            if kanal["type"] == 2:
                if kanal.get("bitrate"):
                    payload["bitrate"] = kanal["bitrate"]
                if kanal.get("user_limit"):
                    payload["user_limit"] = kanal["user_limit"]

            r = await self._request("POST", f"{API}/guilds/{hedef_id}/channels", json=payload)
            if r.status in (200, 201):
                print(f"\033[92m[+]\033[0m Kanal: {kanal['name']}")
            await asyncio.sleep(random.uniform(0.6, 1.2))

        print("\n\033[96m[*]\033[0m Emojiler kopyalaniyor...")
        await self.emojileri_kopyala(kaynak_id, hedef_id)

        print("\n\033[92m[+]\033[0m Sunucu kopyalama tamamlandi.\033[0m")
        return True

    async def orbs_kasma(self):
        if not ORBS_OK:
            print("\033[91m[-]\033[0m discord-self-quest kurulu degil.\033[0m")
            return
        print("\n\033[96m[*]\033[0m Orbs gorevleri baslatiliyor...")
        try:
            with QuestClient(token=self.token) as client:
                user = client.login()
                print(f"\033[92m[+]\033[0m Giris: {user.tag}")
                quests = client.get_active_quests()
                print(f"\033[92m[+]\033[0m {len(quests)} aktif gorev.")
                completed = client.complete_all(verbose=False)
                print(f"\n\033[92m[+]\033[0m {len(completed)} gorev tamamlandi.\033[0m")
        except Exception as e:
            print(f"\033[91m[-]\033[0m Orbs hatasi: {e}\033[0m")

    async def hesap_aktif(self, sure_saniye: int = 3600):
        print(f"\n\033[96m[*]\033[0m Hesap {sure_saniye} saniye aktif tutulacak...")
        r = await self._request("GET", f"{API}/gateway")
        if r.status != 200:
            return
        gw = (await r.json()).get("url")
        if not gw:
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

    async def oyun_rozet(self, sure_saniye: int = 3600):
        print(f"\n\033[96m[*]\033[0m Oyun rozet modu baslatiliyor...")
        print("\033[93m[!]\033[0m Discord oyun rozetleri sadece masaustu istemcisi ile kazanilir.\033[0m")
        print("\033[93m[!]\033[0m Bu mod hesabi cevrimici tutar, rozet ilerlemesi icin Discord Desktop gerekir.\033[0m")
        await self.hesap_aktif(sure_saniye)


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
        print("\033[92m[+]\033[0m Token kaydedildi.")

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
        print("  \033[92m[4]\033[0m Oyun Rozet Kasma")
        print("  \033[92m[5]\033[0m Token'i Kaldir")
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
            sure = input("\033[93m[?]\033[0m Sure (saniye, varsayilan 3600): ").strip()
            sure = int(sure) if sure.isdigit() else 3600
            await bot.oyun_rozet(sure)
        elif secim == "5":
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
