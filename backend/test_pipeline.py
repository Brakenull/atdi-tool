# test_pipeline.py
from app.core.arcan_runner import run_arcan_analysis
from app.core.etl_processor import process_arcan_graph_to_df

# Cấu hình thử nghiệm
PROJECT = "SmashIt"
CODE_DIR = "C:\\Users\\brake\\Local\\Programming\\DA2\\server"
OUT_DIR = "C:\\Users\\brake\\Local\\Programming\\atdi-tool\\arcan\\output"
FILTER_DIR = "C:\\Users\\brake\\Local\\Programming\\atdi-tool\\arcan\\filter"

# Bước 1: Kích hoạt Phân tích tĩnh ngầm
db_path = run_arcan_analysis(PROJECT, CODE_DIR, OUT_DIR, FILTER_DIR)

# Bước 2: Tự động ETL chuyển đổi sang DataFrame
df_smells = process_arcan_graph_to_df(db_path)

# In thử kết quả bảng DataFrame thu được
print(df_smells.head())