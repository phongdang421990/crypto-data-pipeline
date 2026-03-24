import os
import requests
import zipfile

# -- cau hinh thong so ---
SYMBOL="BTCUSDT"
INTERVAL="1m"
MONTHS=["2024-01","2024-02"]

# -- TU DONG LAY DUONG DAN GOC CUA PROJECT
# LUI 3 CAP: binance_api.py ->ingestion ->src->crypto_data_pipeline
PROJECT_ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW_DIR=os.path.join(PROJECT_ROOT,"data","raw")
EXTRACTED_DIR=os.path.join(PROJECT_ROOT,"data","extracted")

os.makedirs(RAW_DIR,exist_ok=True)
os.makedirs(EXTRACTED_DIR,exist_ok=True)


def download_and_extract_binance_data():
    """Ham tu dong tai va giai nen du lieu tu binance"""
    print(f"Bat dau quy trinh ingestion. Du lieu se luu tai :{RAW_DIR}")
    for month in MONTHS:
        file_name=f"{SYMBOL}-{INTERVAL}-{month}.zip"
        url=f"https://data.binance.vision/data/spot/monthly/klines/{SYMBOL}/{INTERVAL}/{file_name}"
        zip_path=os.path.join(RAW_DIR,file_name)

        print(f"Dang tai du lieu thang {month}...")
        response=requests.get(url)

        if response.status_code==200:
            with open(zip_path,'wb') as file:
                file.write(response.content)
            print(f"->Da ta i xong:{file_name}")

            print(f"Dang giai nen {file_name}...")
            with zipfile.ZipFile(zip_path,"r") as zip_ref:
                zip_ref.extractall(EXTRACTED_DIR)
            print(f"da giai nen thanh cong vao {EXTRACTED_DIR}")
        else:
            print("->Loi: khong tim thay du lieu tai URL : {url}")
if __name__=="__main__":
    download_and_extract_binance_data()
    print("\nHoan thanh buoc ingestion")