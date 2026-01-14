import time

class VehicleECU:
    def __init__(self):
        self.vin = "KM-VEH-001"
        self.firmware_version = "v1.0"
        self.secure_state = True

    def boot(self):
        print("=" * 40)
        print("🚗 ECU VEHICULE – DÉMARRAGE")
        print("=" * 40)
        print(f"🆔 VIN : {self.vin}")
        print(f"📦 Firmware actuel : {self.firmware_version}")

    def verify_security(self):
        print("🔐 Vérification sécurité ECU...")
        time.sleep(1)
        if self.secure_state:
            print("✅ ECU sécurisé – confiance établie")
            return True
        else:
            print("❌ ECU compromis")
            return False

    def install_update(self, new_version):
        print("⬇️ Téléchargement FOTA...")
        time.sleep(1)
        print("⚙️ Installation en cours...")
        time.sleep(2)
        self.firmware_version = new_version
        print(f"✅ Mise à jour réussie → {self.firmware_version}")

if __name__ == "__main__":
    vehicle = VehicleECU()
    vehicle.boot()

    if vehicle.verify_security():
        vehicle.install_update("v1.1")

    print("🚗 ECU prêt à rouler")
