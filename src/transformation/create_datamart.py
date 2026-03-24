import duckdb
import os

# cau hinh duong dan
PROJECT_ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# thu muc chua cac file parquet ( data lake)
PROCESSED_DIR=os.path.join(PROJECT_ROOT,'data','processed')
# file co so du lieu duckdb
DB_PATH=os.path.join(PROJECT_ROOT,'data','crypto_warehouse.duckdb')

def build_data_mart():
    print("1 .Khoi tao duckdb engine...")
    #ket noi toi file duckdb ( neu file chua co, he thong se tu khoi tao)
    con=duckdb.connect(DB_PATH)
    # duong dan dai dien cho toan bo file parquet nam sau trong cac thu muc year/month

    parquet_path=f"{PROCESSED_DIR}/*/*/*.parquet"
    print("2 Dang thuc thi quy trinh ELT (Extract - Laod- Transform)...")
    # tu duy set-based: dung sql de chuyen append-onlt ( phut) thanh dailt snapshot( ngay)\
    query= f"""
        CREATE OR REPLACE TABLE mart_daily_btc_snapshot AS
        SELECT
            CAST(open_time AS DATE) AS trade_date,
            MIN(low) AS daily_low,
            MAX(high) AS daily_high,
            SUM(volume) AS total_volume,
            COUNT(*) AS minute_ticks
        FROM read_parquet('{parquet_path}')
        GROUP BY CAST(open_time as DATE)
        ORDER BY trade_date;
    """
    # thuc thi lenh sql
    con.execute(query)

    # --- 3. Kiem tra ket qua
    print("\n3. Xem thu 5 dong dau tien trong bang Data Mart vua tao")
    # Chuyen ket qua truy van SQL thanh Pandas DataFrame de in ra cho dep
    result = con.execute("SELECT * from mart_daily_btc_snapshot LIMIT 5").fetchdf()
    print(result)

    # dong ket noi de giai phong file
    con.close()
    print(f"\n-> Hoan thanh ! Database da duoc luu tai : {DB_PATH}")

if __name__=="__main__":
    build_data_mart()


    