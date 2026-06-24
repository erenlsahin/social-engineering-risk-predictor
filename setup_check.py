import sys
import subprocess
import importlib.util

# Kütüphane boyut tahminleri (MB)
SIZE_ESTIMATES = {
    'streamlit': 15,
    'pandas': 15,
    'numpy': 20,
    'scikit-learn': 12,
    'joblib': 3,
    'plotly': 10
}

def is_package_installed(package_name):
    import_name = 'sklearn' if package_name.lower() == 'scikit-learn' else package_name.lower()
    spec = importlib.util.find_spec(import_name)
    return spec is not None

def check_requirements():
    print("==================================================")
    print("   Sosyal Mühendislik Analizi - Sistem Kontrolü")
    print("==================================================")
    
    try:
        with open('requirements.txt', 'r') as f:
            requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    except FileNotFoundError:
        print("\n[!] Hata: 'requirements.txt' bulunamadı.")
        sys.exit(1)

    missing_packages = []
    total_size = 0
    
    print("[*] Kurulu kütüphaneler kontrol ediliyor...")
    for req in requirements:
        package_name = req.split('==')[0].split('>=')[0].strip()
        
        if not is_package_installed(package_name):
            missing_packages.append(package_name)
            total_size += SIZE_ESTIMATES.get(package_name.lower(), 5)

    if not missing_packages:
        print("[+] Tüm kütüphaneler kurulu. Uygulama başlatılıyor...")
        print("==================================================\n")
        sys.exit(0)
    
    print("\n[!] Aşağıdaki kütüphanelerin kurulması gerekiyor:")
    for pkg in missing_packages:
        size = SIZE_ESTIMATES.get(pkg.lower(), 5)
        print(f"    -> {pkg} (~{size} MB)")
        
    print(f"\n    (Toplam tahmini boyut: ~{total_size} MB)")
    print("--------------------------------------------------")
    
    response = input("Eksik kütüphaneleri şimdi kurmak istiyor musunuz? (e/h): ")
    
    if response.strip().lower() == 'e':
        print("\n[*] Kurulum başlatılıyor... Lütfen bekleyin.")
        print("==================================================")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing_packages)
            print("\n[+] Kurulum başarıyla tamamlandı!")
            sys.exit(0)
        except subprocess.CalledProcessError:
            print("\n[-] HATA: Kurulum sırasında bir sorun oluştu.")
            sys.exit(1)
    else:
        print("\n[-] İşlem kullanıcı tarafından iptal edildi.")
        sys.exit(1)

if __name__ == "__main__":
    check_requirements()
