# loader_script.py

import redis
import pandas as pd
import sys

# --- Các hằng số cấu hình ---
REDIS_SERVER_HOST = 'localhost'
REDIS_SERVER_PORT = 6379
DATA_SOURCE_FILE = 'customer_data.csv'

def migrate_csv_to_redis():
    """
    Kịch bản này thực hiện việc đọc dữ liệu từ tệp CSV
    và ghi vào cơ sở dữ liệu Redis dưới dạng các Hash.
    """
    print("--- Bắt đầu quy trình nạp dữ liệu ---")
    
    # Bước 1: Kết nối đến Redis
    print(f"Đang thiết lập kết nối tới Redis tại {REDIS_SERVER_HOST}:{REDIS_SERVER_PORT}...")
    try:
        redis_client = redis.Redis(
            host=REDIS_SERVER_HOST, 
            port=REDIS_SERVER_PORT, 
            db=0, 
            charset="utf-8", 
            decode_responses=True
        )
        redis_client.ping()
        print("Kết nối Redis thành công!")
    except redis.exceptions.ConnectionError as err:
        print(f"Lỗi kết nối Redis: {err}", file=sys.stderr)
        return

    # Bước 2: Đọc dữ liệu từ tệp CSV
    print(f"Đang đọc tệp nguồn: {DATA_SOURCE_FILE}...")
    try:
        dataframe = pd.read_csv(DATA_SOURCE_FILE)
        record_count = len(dataframe)
        print(f"Đọc tệp thành công, tìm thấy {record_count} bản ghi.")
    except FileNotFoundError:
        print(f"Không tìm thấy tệp: {DATA_SOURCE_FILE}", file=sys.stderr)
        return
    except Exception as e:
        print(f"Đã xảy ra lỗi khi đọc tệp CSV: {e}", file=sys.stderr)
        return

    # Bước 3: Lặp qua dữ liệu và ghi vào Redis
    print("Bắt đầu ghi dữ liệu vào Redis. Vui lòng chờ...")
    records_processed = 0
    for _, row in dataframe.iterrows():
        customer_id = row.get('customer_id')
        if not customer_id:
            continue
            
        key = f"customer:{customer_id}"
        data_mapping = row.to_dict()
        
        redis_client.hset(key, mapping=data_mapping)
        records_processed += 1
        print(f"  -> Đã xử lý bản ghi {records_processed}/{record_count} với key: {key}")

    print("\n--- Quy trình hoàn tất ---")
    print(f"Đã nạp thành công {records_processed} bản ghi vào Redis.")

if __name__ == "__main__":
    migrate_csv_to_redis()