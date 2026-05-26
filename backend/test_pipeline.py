# backend/test_pipeline.py
import os
import logging
from app.core.arcan_runner import run_arcan_analysis
from app.core.etl_processor import process_arcan_graph_to_df
from app.core.atdi_calculator import calculate_atdi_predictions  # Gọi hàm tích hợp của bạn

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def main():
    # Cấu hình các đường dẫn làm việc thực tế trên máy của bạn
    project_name = "SmashIt"
    project_path = r"C:\Users\brake\Local\Programming\DA2\server"
    output_dir = r"C:\Users\brake\Local\Programming\atdi-tool\arcan\output"
    filter_dir = r"C:\Users\brake\Local\Programming\atdi-tool\arcan\filter"

    logger.info("=== KHỞI CHẠY KIỂM THỬ TOÀN DIỆN PIPELINE ATDI DENSITY ===")

    # Bước 1: Kích hoạt Docker ARCAN quét code sinh GraphML
    arcan_path = run_arcan_analysis(project_name, project_path, output_dir, filter_dir)

    # Bước 2: NetworkX ETL đọc file GraphML xử lý cạnh hai chiều
    df_features = process_arcan_graph_to_df(arcan_path)

    # Bước 3: Nạp ma trận sang bộ điều phối đơn để tính toán tích hợp
    pipeline_output = calculate_atdi_predictions(
        df_features,
        model_dir_path=None,
        project_path_host=project_path  # <--- TRUYỀN ĐƯỜNG DẪN ĐỂ HÀM ĐẾM ĐƯỢC TỔNG LOC VẬT LÝ
    )

    # Tách dữ liệu từ Dictionary đầu ra
    df_final_table = pipeline_output["detailed_smells"]

    # 4. IN KẾT QUẢ ĐỒ ÁN CHUẨN MỰC LÊN CONSOLE TERMINAL
    print("\n" + "=" * 75)
    print(" BẢNG KẾT QUẢ CHI TIẾT TỪNG THÀNH PHẦN DÍNH MÙI KIẾN TRÚC")
    print("=" * 75)
    print(df_final_table[
              ["smell_id", "smell_type", "affected_component", "Size", "severity", "atdi", "alert_level"]].to_string())
    print("=" * 75)
    print(" 📊 THÔNG SỐ HIỂN THỊ WIDGET TRÊN WEB DASHBOARD:")
    print(f" -> Tổng số dòng code thực tế dự án (Total LOC) : {pipeline_output['total_loc']} dòng")
    print(f" -> Tổng chỉ số nợ kiến trúc tích lũy (Total ATDI): {pipeline_output['total_atdi']} điểm")
    print(f" -> MẬT ĐỘ NỢ KIẾN TRÚC (ATDI DENSITY)           : {pipeline_output['atdi_density']} / 1K dòng code")
    print("=" * 75 + "\n")


if __name__ == "__main__":
    main()