# config.py

MAX_LIVES = 3
REGEN_TIME_SECONDS = 300
PAID_SPIN_COST = 30

MONSTERS = {
    "0": {"name": "🎯 Eğitim Kuklası", "hp": 50, "reward": 20},
    "99": {"name": "👻 Hata Hayaleti", "hp": 80, "reward": 35},
    "1": {"name": "👾 Glitch Slime", "hp": 120, "reward": 40},
    "2": {"name": "🐺 Cyber Wolf", "hp": 160, "reward": 60},
    "3": {"name": "🗿 Memory Golem", "hp": 200, "reward": 80},
    "4": {"name": "🦇 Syntax Bat", "hp": 240, "reward": 100},
    "5": {"name": "🔥 Logic Drake", "hp": 280, "reward": 130},
    "6": {"name": "💀 Null Wraith", "hp": 320, "reward": 160},
    "7": {"name": "⚔️ Algorithm Knight", "hp": 360, "reward": 200},
    "8": {"name": "🧙‍♂️ Binary Lich", "hp": 400, "reward": 250},
    "9": {"name": "👹 Corporate Titan", "hp": 450, "reward": 300},
    "10": {"name": "🐉 Quantum Dragon (FINAL BOSS)", "hp": 600, "reward": 500}
}

SHOP_ITEMS = {
    "🧪 İksirler & Savaş Jokerleri": [
        {"id": "p_fifty", "name": "📜 50/50 Parşömeni (2 Yanlışı Eler)", "price": 40, "type": "consumable"},
        {"id": "p_freeze", "name": "❄️ Zaman İksiri (+15sn Rush)", "price": 50, "type": "consumable"},
        {"id": "p_feather", "name": "🪶 Anka Tüyü (+1 ❤️ Can)", "price": 60, "type": "consumable"}
    ],
    "🎭 Avatarlar": [
        {"id": "a1", "name": "🧙‍♂️ Wizard", "price": 100, "type": "avatar"},
        {"id": "a2", "name": "🥷 Ninja", "price": 150, "type": "avatar"},
        {"id": "a3", "name": "🤖 Robot", "price": 200, "type": "avatar"},
        {"id": "a4", "name": "🦁 Lion King", "price": 300, "type": "avatar"},
        {"id": "a5", "name": "🐉 Dragon Master", "price": 500, "type": "avatar"}
    ],
    "🏷️ Unvanlar": [
        {"id": "t1", "name": "Novice Learner", "price": 50, "type": "title"},
        {"id": "t2", "name": "Word Hunter", "price": 120, "type": "title"},
        {"id": "t3", "name": "Vocab Master", "price": 250, "type": "title"},
        {"id": "t4", "name": "Language Legend", "price": 500, "type": "title"}
    ]
}

DEFAULT_WORDS = {
    "0": {"name": "Level 0: Benim Kelimelerim", "words": []},
    "99": {"name": "⚠️ Hatalı Kelimelerim (Tekrar Et)", "words": []},
    "1": {
        "name": "Level 1: Temel Yazılım",
        "words": [
            {"en": "variable", "tr": "degisken"},
            {"en": "loop", "tr": "dongu"},
            {"en": "array", "tr": "dizi"},
            {"en": "string", "tr": "metin"},
            {"en": "database", "tr": "veri tabani"},
            {"en": "memory", "tr": "hafiza"},
            {"en": "file", "tr": "dosya"},
            {"en": "error", "tr": "hata"}
        ]
    },
    "2": {
        "name": "Level 2: Bilgisayar Bilimleri",
        "words": [
            {"en": "algorithm", "tr": "algoritma"},
            {"en": "pointer", "tr": "isaretci"},
            {"en": "function", "tr": "fonksiyon"},
            {"en": "compiler", "tr": "derleyici"},
            {"en": "structure", "tr": "yapi"},
            {"en": "network", "tr": "ag"},
            {"en": "server", "tr": "sunucu"}
        ]
    },
    "3": {
        "name": "Level 3: Nesne Yönelim & Mantık",
        "words": [
            {"en": "recursion", "tr": "ozyineleme"},
            {"en": "inheritance", "tr": "kalitim"},
            {"en": "condition", "tr": "kosul"},
            {"en": "framework", "tr": "iskelet"},
            {"en": "security", "tr": "guvenlik"},
            {"en": "statement", "tr": "ifade"}
        ]
    },
    "4": {
        "name": "Level 4: Günlük İngilizce - Kolay",
        "words": [
            {"en": "achieve", "tr": "basarmak"},
            {"en": "benefit", "tr": "fayda"},
            {"en": "challenge", "tr": "zorluk"},
            {"en": "discover", "tr": "kesfetmek"},
            {"en": "effort", "tr": "caba"},
            {"en": "purpose", "tr": "amac"}
        ]
    },
    "5": {
        "name": "Level 5: Günlük İngilizce - Orta",
        "words": [
            {"en": "accomplish", "tr": "tamamlamak"},
            {"en": "determine", "tr": "belirlemek"},
            {"en": "enhance", "tr": "artirmak"},
            {"en": "maintain", "tr": "surdurmek"},
            {"en": "efficient", "tr": "verimli"},
            {"en": "solution", "tr": "cozum"}
        ]
    },
    "6": {
        "name": "Level 6: İleri Yazılım Sistemleri",
        "words": [
            {"en": "vulnerability", "tr": "zafiyet"},
            {"en": "concurrency", "tr": "eszamanlilik"},
            {"en": "polymorphism", "tr": "cok bicimlilik"},
            {"en": "encapsulation", "tr": "kapsulleme"},
            {"en": "abstraction", "tr": "soyutlama"}
        ]
    },
    "7": {
        "name": "Level 7: Akademik İngilizce - 1",
        "words": [
            {"en": "substantial", "tr": "kayda deger"},
            {"en": "inevitable", "tr": "kacinilmaz"},
            {"en": "perspective", "tr": "bakis acisi"},
            {"en": "ambiguous", "tr": "belirsiz"},
            {"en": "consistent", "tr": "tutarli"}
        ]
    },
    "8": {
        "name": "Level 8: Akademik İngilizce - 2",
        "words": [
            {"en": "unprecedented", "tr": "emsalsiz"},
            {"en": "meticulous", "tr": "titiz"},
            {"en": "simultaneously", "tr": "ayni anda"},
            {"en": "comprehensive", "tr": "kapsamli"},
            {"en": "hypothesis", "tr": "varsayim"}
        ]
    },
    "9": {
        "name": "Level 9: İş İngilizcesi",
        "words": [
            {"en": "negotiation", "tr": "pazarlik"},
            {"en": "collaboration", "tr": "is birligi"},
            {"en": "deadline", "tr": "son teslim tarihi"},
            {"en": "objective", "tr": "hedef"},
            {"en": "strategy", "tr": "strateji"}
        ]
    },
    "10": {
        "name": "🏆 BÜYÜK TEKRAR (1-9 Bölümler)",
        "words": []
    }
}