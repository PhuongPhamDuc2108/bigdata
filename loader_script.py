# loader_script.py
import redis
import pandas as pd
import time

# --- CẤU HÌNH ---
REDIS_HOST = 'localhost'
REDIS_PORT = 6379
CSV_FILE_PATH = 'netflix_titles.csv'  # Tên file CSV của bạn
KEY_PREFIX = 'netflix:'  # Tiền tố mới cho key
ID_COLUMN = 'show_id'  # Cột dùng làm ID duy nhất

# --- KẾT NỐI TỚI REDIS ---
print("Connecting to Redis...")
try:
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)
    r.ping()
    print("Successfully connected to Redis.")
except Exception as e:
    print(f"Could not connect to Redis. Error: {e}")
    exit()

# --- BẮT ĐẦU IMPORT ---
print(f"Reading data from {CSV_FILE_PATH}...")
start_time = time.time()
total_rows_processed = 0

try:
    # Đọc file CSV, giữ các giá trị NaN dưới dạng chuỗi rỗng thay vì đối tượng NaN
    df = pd.read_csv(CSV_FILE_PATH).fillna('')

    # Bắt đầu một pipeline để tăng tốc độ import
    pipe = r.pipeline()

    print("Starting to load data into Redis...")
    for index, row in df.iterrows():
        # Lấy giá trị từ cột show_id
        unique_id = row[ID_COLUMN]

        # Tạo key cho Redis, ví dụ: "netflix:s1", "netflix:s2"
        redis_key = f"{KEY_PREFIX}{unique_id}"

        # Chuyển đổi toàn bộ dòng thành dictionary, đảm bảo tất cả giá trị là string
        record_map = {str(k): str(v) for k, v in row.to_dict().items()}

        # Thêm lệnh HSET vào pipeline
        pipe.hset(redis_key, mapping=record_map)

        total_rows_processed += 1

        # Để tránh pipeline quá lớn, thực thi sau mỗi 1000 lệnh
        if total_rows_processed % 1000 == 0:
            pipe.execute()
            print(f"  -> Imported {total_rows_processed} records...")
            # Bắt đầu pipeline mới
            pipe = r.pipeline()

    # Thực thi các lệnh còn lại trong pipeline
    pipe.execute()

    end_time = time.time()
    print("\n🎉 Data loading complete!")
    print(f"Loaded {total_rows_processed} records in {end_time - start_time:.2f} seconds.")

except FileNotFoundError:
    print(f"Error: The file {CSV_FILE_PATH} was not found.")
except KeyError:
    print(f"Error: Column '{ID_COLUMN}' not found in the CSV file. Please check the ID_COLUMN variable.")
except Exception as e:
    print(f"An error occurred during data loading: {e}")