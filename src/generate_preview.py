import os

# =================配置区域=================
# 源数据目录
SOURCE_DIR = "/mnt/drive2/heke/zhihurec_datascience/data"
# 输出文件路径 (生成在同一级目录，方便查看)
OUTPUT_FILE = os.path.join(SOURCE_DIR, "00_all_data_preview_top10.csv")
# 每个文件截取的行数
SAMPLE_ROWS = 10
# =========================================

def generate_summary():
    print(f"🚀 开始生成数据采样快照...")
    print(f"📂 源目录: {SOURCE_DIR}")
    print(f"💾 目标文件: {OUTPUT_FILE}")

    # 获取目录下所有csv文件
    files = [f for f in os.listdir(SOURCE_DIR) if f.endswith(".csv")]
    # 按文件名排序，保证输出顺序固定
    files.sort()

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f_out:
        # 写入总标题
        f_out.write("========================================================\n")
        f_out.write(" ZHIHUREC DATASET - TOP 10 ROWS PREVIEW REPORT\n")
        f_out.write("========================================================\n\n")

        count = 0
        for filename in files:
            # 跳过生成的这个预览文件本身，防止死循环
            if filename == "00_all_data_preview_top10.csv":
                continue
            
            file_path = os.path.join(SOURCE_DIR, filename)
            
            print(f" -> 正在读取: {filename}")
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f_in:
                    # 1. 写入分隔符，明确告知这是哪个文件
                    f_out.write(f"FILE_NAME: ,{filename}\n") # 加上逗号是为了在Excel里看起来像个单元格
                    f_out.write("-" * 50 + "\n")
                    
                    # 2. 读取表头和前N行
                    # 因为我们刚才加了表头，所以第1行就是Schema
                    for i in range(SAMPLE_ROWS + 1): # +1 是因为包含表头
                        line = f_in.readline()
                        if not line: break # 文件行数不足的情况
                        f_out.write(line)
                    
                    # 3. 写入空行隔开
                    f_out.write("\n\n")
                    count += 1
            except Exception as e:
                print(f"❌ 读取 {filename} 失败: {e}")

    print("=" * 50)
    print(f"🎉 成功！共处理了 {count} 个文件。")
    print(f"👉 请查看生成的文件: {OUTPUT_FILE}")

if __name__ == "__main__":
    generate_summary()