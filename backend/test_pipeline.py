# test_pipeline.py
import logging
from app.core.arcan_runner import run_arcan_analysis
from app.core.atdi_calculator import calculate_atdi_predictions
from app.core.etl_processor import process_arcan_graph_to_df

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    # Cấu hình thử nghiệm
    project_name = "antlr"
    project_path = "C:\\Users\\brake\\Local\\Repo\\antlr4"
    output_dir = "C:\\Users\\brake\\Local\\Programming\\atdi-tool\\arcan\\output"
    filter_dir = "C:\\Users\\brake\\Local\\Programming\\atdi-tool\\arcan\\filter"

    logger.info("=== KHỞI CHẠY HỆ THỐNG KIỂM THỬ PIPELINE ATDI TOOL ===")
    # BƯỚC 1: Kích hoạt container ARCAN quét mã nguồn sinh file GraphML
    try:
        db_path = run_arcan_analysis(project_name, project_path, output_dir, filter_dir)
    except Exception as e:
        logger.error(f"Lỗi bước 1: {str(e)}")
        return

    # Bước 2: Tự động ETL chuyển đổi sang DataFrame
    df_features = process_arcan_graph_to_df(db_path)

    # BƯỚC 3: NẠP AI LIGHTGBM DỰ ĐOÁN ĐỘ NGHIÊM TRỌNG VÀ TÍNH ATDI
    df_final_results = calculate_atdi_predictions(df_features, model_dir_path=None)

    # 4. Hiển thị bảng tổng kết trực quan ngay trên Terminal
    print("\n" + "=" * 50)
    print(" BẢNG KẾT QUẢ ĐỒ ÁN: CHỈ SỐ NỢ KỸ THUẬT KIẾN TRÚC (ATDI)")
    print("=" * 50)
    print(df_final_results[
              ["smell_id", "smell_type", "affected_component", "Size", "severity", "atdi", "alert_level"]].to_string())
    print("=" * 50)
    print(f" TỔNG CHỈ SỐ ATDI TOÀN HỆ THỐNG: {df_final_results['atdi'].sum():.4f}")
    print("=" * 50 + "\n")

if __name__ == "__main__":
    main()