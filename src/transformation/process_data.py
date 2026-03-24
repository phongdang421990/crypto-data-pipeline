import os
import glob
import pandas as pd

# -- cau hinh duong dan
# lui 3 cap: prcocess_data.py - > transformation-> src - > crypto_data_pipeline
PROJECT_ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXTRACTED_DIR=os.path.join(PROJECT_ROOT,'data','extracted')
PROCESSED_DIR=os.path.join(PROJECT_ROOT,'data','processed')
#  ten cot chuan cua he thong binace ( raw csv khong co header)

COLUMNS = [
    "open_time","open","high","low","close","volume",
    "close_time","quote_acess_volume","number_of_trades",
    "taker_buy_base_asset_volume","taker_buy_quote_asset_volume","ignore"

]

# loc bo cac cot rac, chi giu lai cac cott can cho phan tich DM/ML
USEFUL_COLUMNS=["open_time","open","high","low","close","volume"]

def process_and_save_data():
    print(f"bat dau quy trinh Transformation...")

    # lay danh sach toan bo file csv trong thu muc extracted
    csv_files=glob.glob(os.path.join(EXTRACTED_DIR,"*.csv"))
    if not csv_files:
        print(f"Khong tim thay file csv nao de xu ly")
        return
    # doc va gop du lieu
    df_list=[]
    for file in csv_files:
        #doc tung file,ep ten cot va chi lay nhung cot can thiet de tiet kiem RAM
        df_temp=pd.read_csv(file,names=COLUMNS,usecols=USEFUL_COLUMNS)
        df_list.append(df_temp)

    # gop tat ca thanh 1 df duy nhat
    df=pd.concat(df_list,ignore_index=True)
    print(f"da gop thanh cong {len(df)} dong du lieu")

    # transformation
    print("dang bien doi kieu du lieu")

    # thoi gian cua binance la dang unix epoch ( miliseconds)
    # # ta dung duy nhat 1 dong lenh de bien doi toan bo code ( khong dung vong ap for)
    df['open_time']=pd.to_datetime(df['open_time'],unit='ms')
    # ep kieu du lieu dang so thuc (  float32 thay vi float62 de tiet kiem mot nua RAM)
    for col in ['open','high','low','close','volume']:
        df[col]=df[col].astype('float32')
    # tao them 2 cot year va month de lam khoa phan vung ( partition keys)\
    df['year']=df['open_time'].dt.year
    df['month']=df['open_time'].dt.month

    # luu duoi dang parquet co partition
    print("dang ghi du lieu ra data lake ( parquet format)")
    # lenh nay se tu tao ra cac thu muc con co dang year=.../month=...
    df.to_parquet(
        PROCESSED_DIR,
        engine='pyarrow',
        partition_cols=['year','month'],
        index=False
    )   
    print(f"--> hoan thanh! du lieu da duoc luu tai : {PROCESSED_DIR}")

if __name__=="__main__":
    process_and_save_data()


