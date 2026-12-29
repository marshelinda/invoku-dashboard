import random
from core.database import SessionLocal, engine, Base
from core.security import hash_password
from models.user import User
from models.category import Category
from models.product import Product
from models.transaction import Transaction

# Supaya hasil random selalu konsisten setiap kali seed dijalankan
random.seed(42)

CATEGORIES_DATA = [
    {"code": "LPT", "name": "Laptop & Ultrabook", "description": "Laptop bisnis, gaming, ultrabook, dan workstation mobile"},
    {"code": "DSK", "name": "PC Desktop & Workstation", "description": "PC rakitan, mini PC, all-in-one, dan workstation tower"},
    {"code": "MON", "name": "Monitor & Display", "description": "Monitor kantor, gaming, ultrawide, 4K, dan commercial display"},
    {"code": "CPU", "name": "Processor & Motherboard", "description": "CPU desktop, server processor, dan motherboard berbagai chipset"},
    {"code": "RAM", "name": "Memori RAM", "description": "RAM DDR4, DDR5, SO-DIMM laptop, dan ECC server memory"},
    {"code": "VGA", "name": "Kartu Grafis (GPU)", "description": "VGA gaming, kartu grafis workstation, dan akselerator AI"},
    {"code": "SSD", "name": "SSD & NVMe Storage", "description": "SSD SATA, NVMe M.2 PCIe Gen3/Gen4/Gen5, dan SSD eksternal"},
    {"code": "HDD", "name": "HDD & NAS Storage", "description": "Harddisk internal, eksternal, surveillance, dan NAS enterprise"},
    {"code": "PSU", "name": "Power Supply & Casing", "description": "PSU modular 80+, casing ATX/ITX, dan cooling fan"},
    {"code": "NET", "name": "Router & Access Point", "description": "Router Wi-Fi 6/6E, mesh system, dan enterprise access point"},
    {"code": "SWT", "name": "Switch & Kabel Jaringan", "description": "Managed/unmanaged switch, PoE switch, kabel LAN Cat6/Cat6A, SFP+"},
    {"code": "KBM", "name": "Keyboard & Mouse", "description": "Keyboard mekanik, wireless combo, mouse ergonomis, dan gaming"},
    {"code": "HUB", "name": "Hub, Dock & Adapter", "description": "USB-C hub, Thunderbolt dock, konverter HDMI/DP, dan card reader"},
    {"code": "AUD", "name": "Audio & Headset", "description": "Headset kantor, TWS, microphone kondenser, dan speaker conference"},
    {"code": "CAM", "name": "Webcam & Video Capture", "description": "Webcam Full HD/4K, kamera conference, dan capture card HDMI"},
    {"code": "PWR", "name": "UPS & Stabilizer", "description": "UPS line-interactive, online UPS, stabilizer AVR, dan PDU rack"},
    {"code": "CHG", "name": "Charger & Power Bank", "description": "Charger GaN, adaptor laptop universal, dan power bank PD"},
    {"code": "PRT", "name": "Printer & Scanner", "description": "Printer laser, inkjet, thermal receipt, dan barcode scanner"},
    {"code": "TAB", "name": "Tablet & Smart Device", "description": "Tablet Android/iPadOS, stylus, smart plug, dan IoT sensor"},
    {"code": "SEC", "name": "CCTV & Security Device", "description": "IP camera, NVR, DVR, dan access control biometric"},
]

BRANDS_BY_CAT = {
    "LPT": ["ASUS", "Lenovo", "Dell", "HP", "Acer", "Apple", "MSI"],
    "DSK": ["Dell", "HP", "Lenovo", "ASUS", "Intel NUC", "Apple"],
    "MON": ["LG", "Dell", "Samsung", "ASUS", "BenQ", "ViewSonic", "AOC"],
    "CPU": ["Intel", "AMD", "ASUS", "MSI", "Gigabyte", "ASRock"],
    "RAM": ["Corsair", "Kingston", "G.Skill", "TeamGroup", "Crucial", "Samsung"],
    "VGA": ["ASUS", "MSI", "Gigabyte", "Zotac", "PNY", "Sapphire"],
    "SSD": ["Samsung", "WD", "Kingston", "Crucial", "SanDisk", "Lexar", "TeamGroup"],
    "HDD": ["WD", "Seagate", "Toshiba", "Synology"],
    "PSU": ["Seasonic", "Corsair", "Cooler Master", "Be Quiet!", "NZXT", "Fractal"],
    "NET": ["TP-Link", "Ubiquiti", "MikroTik", "ASUS", "Netgear", "Cisco", "Aruba"],
    "SWT": ["TP-Link", "Cisco", "Ubiquiti", "MikroTik", "Netgear", "D-Link", "Ugreen"],
    "KBM": ["Logitech", "Keychron", "Razer", "SteelSeries", "Akko", "Royal Kludge", "Microsoft"],
    "HUB": ["Anker", "Ugreen", "Dell", "Belkin", "Baseus", "Vention"],
    "AUD": ["Jabra", "Logitech", "Sony", "Audio-Technica", "Fifine", "HyperX", "Sennheiser"],
    "CAM": ["Logitech", "Elgato", "Razer", "AverMedia", "Jabra", "Sony"],
    "PWR": ["APC", "Eaton", "ICA", "Prolink", "CyberPower"],
    "CHG": ["Anker", "Ugreen", "Baseus", "Aukey", "Samsung", "Apple"],
    "PRT": ["Epson", "HP", "Canon", "Brother", "Honeywell", "Zebra"],
    "TAB": ["Samsung", "Apple", "Xiaomi", "Huawei", "Lenovo", "TP-Link Tapo"],
    "SEC": ["Hikvision", "Dahua", "Ezviz", "TP-Link VigI", "ZKTeco"],
}

ITEMS_BY_CAT = {
    "LPT": (["VivoBook 14", "ThinkPad E14", "Latitude 5440", "ProBook 450", "Swift Go 14", "Zenbook 14", "MacBook Air M2"], ["i5/16GB/512GB", "i7/16GB/1TB", "Ryzen 5/16GB/512GB", "Ryzen 7/32GB/1TB"], (7500000, 22000000), "Unit"),
    "DSK": (["OptiPlex 7010", "ProDesk 400", "ThinkCentre M70q", "Mini PC PN64", "Workstation Z2"], ["i5/16GB/512GB", "i7/32GB/1TB", "i9/64GB/2TB"], (6500000, 25000000), "Unit"),
    "MON": (["24\" IPS FHD", "27\" QHD 144Hz", "27\" 4K USB-C", "32\" 4K HDR", "34\" Ultrawide Curved"], ["75Hz", "100Hz", "144Hz", "165Hz"], (1450000, 9500000), "Unit"),
    "CPU": (["Core i5-13400", "Core i7-13700K", "Ryzen 5 7600X", "Ryzen 7 7800X3D", "B760M Pro WiFi", "X670E Aorus"], ["Box", "Tray", "ATX", "mATX"], (1800000, 7200000), "Pcs"),
    "RAM": (["Vengeance LPX", "Fury Beast", "Ripjaws S5", "T-Create Expert", "Crucial Pro"], ["8GB DDR4", "16GB (2x8) DDR4", "32GB (2x16) DDR5", "64GB (2x32) DDR5"], (350000, 3600000), "Set"),
    "VGA": (["RTX 4060 8GB", "RTX 4060 Ti 16GB", "RTX 4070 Super 12GB", "RX 7600 XT 16GB", "RTX A2000 Workstation"], ["OC Edition", "Dual Fan", "Triple Fan"], (4200000, 12500000), "Unit"),
    "SSD": (["980 NVMe M.2", "990 Pro NVMe", "Black SN850X", "KC3000 PCIe 4.0", "P3 Plus NVMe", "Extreme Portable"], ["500GB", "1TB", "2TB", "4TB"], (550000, 5400000), "Pcs"),
    "HDD": (["My Passport", "IronWolf NAS", "Barracuda Compute", "Red Plus NAS", "Canvio Basics", "SkyHawk AI"], ["1TB", "2TB", "4TB", "8TB"], (750000, 4200000), "Unit"),
    "PSU": (["Focus GX-650", "RM750e Modular", "MWE Gold 850W", "Pure Power 12M 750W", "H5 Flow Case", "Meshify 2"], ["80+ Bronze", "80+ Gold", "ATX 3.0", "Black"], (750000, 2650000), "Unit"),
    "NET": (["Archer AX23", "UniFi 6 Lite", "RB750Gr3 hEX", "RT-AX55", "Deco X50 Mesh", "Aruba Instant On AP22"], ["Wi-Fi 6", "Dual Band", "Gigabit", "PoE"], (450000, 3400000), "Unit"),
    "SWT": (["SG1016D 16-Port", "SG1024DE 24-Port", "Catalyst 1200", "UniFi Switch Lite 8 PoE", "Kabel LAN Cat6", "SFP+ Transceiver"], ["Unmanaged", "Smart Managed", "PoE+", "305m Roll", "10G"], (250000, 4800000), "Unit"),
    "KBM": (["MX Master 3S", "K2 V2 Mechanical", "MX Keys S", "DeathAdder V3", "G304 Lightspeed", "3068B Plus"], ["Wireless", "Bluetooth", "TKL", "RGB"], (320000, 1950000), "Pcs"),
    "HUB": (["USB-C Hub 7-in-1", "Docking Station WD19S", "Thunderbolt 4 Dock", "Adapter HDMI 4K", "Kabel HDMI 2.1"], ["60Hz", "100W PD", "130W", "2 Meter"], (140000, 3800000), "Pcs"),
    "AUD": (["Evolve2 40 Headset", "WH-1000XM5", "K669B Condenser Mic", "AT2020USB+", "Cloud II Wireless", "Speak2 55"], ["USB-C", "Bluetooth", "Noise Cancelling"], (420000, 4900000), "Unit"),
    "CAM": (["C922 Pro Stream", "Brio 4K Ultra HD", "Cam Link 4K", "Kiyo Pro", "Live Gamer Mini", "PanaCast 20"], ["1080p 60fps", "4K HDR", "USB 3.0"], (950000, 3900000), "Unit"),
    "PWR": (["Back-UPS 650VA", "Back-UPS 1200VA", "Smart-UPS 1500VA", "Stabilizer AVR 1000VA", "Rack PDU 8-Outlet"], ["Line-Interactive", "Online", "LCD"], (550000, 5800000), "Unit"),
    "CHG": (["Prime 67W GaN", "Nexode 100W GaN", "Power Bank 20000mAh", "Power Bank 24000mAh", "Universal Adapter"], ["PD 3.0", "PPS", "65W", "140W"], (190000, 1450000), "Pcs"),
    "PRT": (["EcoTank L3250", "LaserJet Pro M404", "TM-T82X Thermal", "Voyager 1250g Scanner", "ZD220 Label Printer"], ["USB/LAN", "Wi-Fi", "Bluetooth", "Duplex"], (980000, 4500000), "Unit"),
    "TAB": (["Galaxy Tab A9+", "iPad 10th Gen", "Pad 6", "MatePad 11.5", "Tapo P110 Smart Plug"], ["8/128GB", "8/256GB", "Wi-Fi", "Energy Monitor"], (185000, 8200000), "Unit"),
    "SEC": (["ColorVu 2MP IP Cam", "AcuSense 4MP Dome", "NVR 8-Channel", "NVR 16-Channel", "F22 Access Control"], ["PoE", "IR 30m", "Outdoor IP67"], (420000, 4200000), "Unit"),
}


def seed_database(total_products: int = 1000, total_transactions: int = 150):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 1. Seed Users
        if db.query(User).count() == 0:
            admin = User(
                username="admin_invoku",
                email="admin@invoku.id",
                password_hash=hash_password("admin123"),
                role="admin",
            )
            staff = User(
                username="staff_gudang",
                email="staff@invoku.id",
                password_hash=hash_password("staff123"),
                role="staff",
            )
            db.add_all([admin, staff])
            db.commit()
            print("Seeded users: admin@invoku.id / admin123 | staff@invoku.id / staff123")

        # 2. Seed 20 Categories
        cat_map = {}
        for item in CATEGORIES_DATA:
            cat = db.query(Category).filter(Category.code == item["code"]).first()
            if not cat:
                cat = Category(**item)
                db.add(cat)
                db.commit()
                db.refresh(cat)
            cat_map[item["code"]] = cat.id
        print(f"Seeded {len(CATEGORIES_DATA)} categories.")

        # 3. Seed 1.000 Products (Bulk Insert)
        existing_count = db.query(Product).count()
        if existing_count == 0:
            products_to_insert = []
            cat_codes = list(cat_map.keys())
            per_cat = total_products // len(cat_codes)  # 50 produk per kategori

            rack_letters = "ABCDEFGHIJKLMNOPQRST"
            for idx, code in enumerate(cat_codes):
                brands = BRANDS_BY_CAT[code]
                models, specs, (min_p, max_p), unit = ITEMS_BY_CAT[code]
                rack_letter = rack_letters[idx % len(rack_letters)]

                for num in range(1, per_cat + 1):
                    brand = random.choice(brands)
                    model = random.choice(models)
                    spec = random.choice(specs)
                    sku = f"{code}-{num:04d}"
                    name = f"{brand} {model} {spec}"
                    # Variasi harga kelipatan 5.000
                    price = round(random.randint(min_p, max_p) / 5000) * 5000
                    min_stock = random.randint(3, 15)

                    # Distribusi stok: ~15% kritis/menipis, ~85% aman
                    if random.random() < 0.15:
                        stock = random.randint(0, max(0, min_stock - 1))
                    else:
                        stock = random.randint(min_stock, min_stock + 45)

                    zone = random.randint(1, 5)
                    level = random.randint(1, 4)
                    location = f"Rak {rack_letter}{level}-0{zone}"

                    products_to_insert.append(
                        Product(
                            sku=sku,
                            name=name,
                            category_id=cat_map[code],
                            stock=stock,
                            min_stock=min_stock,
                            price=price,
                            unit=unit,
                            location=location,
                        )
                    )

            db.bulk_save_objects(products_to_insert)
            db.commit()
            print(f"Seeded {len(products_to_insert)} products.")
        else:
            print(f"Products already exist ({existing_count} items), skipping product seed.")

        # 4. Seed 150 Sample Transactions
        if db.query(Transaction).count() == 0:
            users = db.query(User).all()
            product_ids = [p.id for p in db.query(Product.id).all()]

            if users and product_ids:
                notes_in = [
                    "Restock bulanan dari distributor resmi",
                    "Penerimaan barang PO gudang pusat",
                    "Penambahan stok buffer kuartal ini",
                    "Retur barang layak jual dari divisi teknis",
                ]
                notes_out = [
                    "Permintaan pengadaan divisi operasional",
                    "Pengiriman ke cabang regional",
                    "Penggantian unit rusak ruang server",
                    "Order proyek instalasi klien korporat",
                ]

                tx_to_insert = []
                for _ in range(total_transactions):
                    ttype = random.choice(["IN", "OUT"])
                    note = random.choice(notes_in if ttype == "IN" else notes_out)
                    tx_to_insert.append(
                        Transaction(
                            product_id=random.choice(product_ids),
                            user_id=random.choice(users).id,
                            type=ttype,
                            quantity=random.randint(1, 12),
                            note=note,
                        )
                    )

                db.bulk_save_objects(tx_to_insert)
                db.commit()
                print(f"Seeded {len(tx_to_insert)} sample transactions.")

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()