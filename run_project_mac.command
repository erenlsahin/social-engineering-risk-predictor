#!/usr/bin/env bash

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo "=========================================================="
echo "      SOSYAL MUHENDISLIK TEZ PROJESI BASLATICI"
echo "=========================================================="
echo ""
echo "[*] Sistem gereksinimleri kontrol ediliyor..."

PY_CMD=""
if command -v python3 &>/dev/null; then
    PY_CMD="python3"
elif command -v python &>/dev/null; then
    PY_CMD="python"
fi

if [ -z "$PY_CMD" ]; then
    echo -e "${YELLOW}[UYARI] Python bulunamadi.${NC}"
    echo ""
    read -p "Python 3.11.9 sürümünü kurmak ister misiniz? (y/n): " INSTALL_CHOICE
    
    if [[ "$INSTALL_CHOICE" == "y" || "$INSTALL_CHOICE" == "Y" ]]; then
        echo ""
        echo "[*] Python paketi indiriliyor..."
        curl -L -o python_installer.pkg https://www.python.org/ftp/python/3.11.9/python-3.11.9-macos11.pkg
        
        if [ $? -ne 0 ]; then
            echo -e "${RED}[HATA] Indirme basarisiz oldu.${NC}"
            exit 1
        fi
        
        echo "[*] Kurulum baslatiliyor..."
        echo -e "${YELLOW}[!] Sifrenizi girmeniz gerekebilir.${NC}"
        sudo installer -pkg python_installer.pkg -target /
        
        rm python_installer.pkg
        
        echo ""
        echo -e "${GREEN}[BASARILI] Python kuruldu!${NC}"
        echo "[!] Lutfen bu Terminal penceresini kapatin ve dosyayi tekrar calistirin."
        exit 0
    else
        echo ""
        echo -e "${RED}[HATA] Python olmadan devam edilemez.${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}[*] Python bulundu. Kutuphaneler kontrol ediliyor...${NC}"

$PY_CMD setup_check.py
if [ $? -ne 0 ]; then
    echo ""
    echo -e "${RED}[HATA] Kurulum asamasinda bir sorun olustu.${NC}"
    exit 1
fi

echo ""
echo "[*] Uygulama baslatiliyor..."
echo "=========================================================="
echo ""
$PY_CMD -m streamlit run app.py

if [ $? -ne 0 ]; then
    echo ""
    echo -e "${RED}[HATA] Uygulama beklenmedik bir sekilde kapandi.${NC}"
    exit 1
fi
