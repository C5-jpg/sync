import os
import shutil

# 定义绝对路径，不再由着系统乱猜
DATA_DIR = "/mnt/drive2/heke/zhihurec_datascience/data"

DATA_SCHEMA = {
    "inter_impression": ["user_id", "answer_id", "impression_time", "click_time"],
    "inter_query": ["user_id", "query_tokens", "query_time"],
    "info_answer": ["answer_id", "question_id", "is_anonymous", "author_id", "is_high_value", "is_editor_recommended", "create_time", "has_picture", "has_video", "num_thanks", "num_likes", "num_comments", "num_collections", "num_dislikes", "num_reports", "num_helpless", "token_ids", "topic_ids"],
    "info_question": ["question_id", "create_time", "num_answers", "num_followers", "num_invitations", "num_comments", "token_ids", "topic_ids"],
    "info_user": ["user_id", "register_time", "gender", "login_freq", "num_followers", "num_followed_topics", "num_followed_questions", "num_answers", "num_questions", "num_comments", "num_thanks_recv", "num_comments_recv", "num_likes_recv", "num_dislikes_recv", "register_type", "register_platform", "is_android", "is_iphone", "is_ipad", "is_pc", "is_mobile_web", "device_model", "device_brand", "platform", "province", "city", "followed_topic_ids"],
    "info_author": ["author_id", "is_excellent_author", "num_followers", "is_excellent_answerer"],
    "info_topic": ["topic_id"],
    "info_token": ["token_id", "embedding_vector"]
}

def force_add_header(filename, columns):
    file_path = os.path.join(DATA_DIR, f"{filename}.csv")
    temp_path = os.path.join(DATA_DIR, f"{filename}_temp.csv")
    
    if not os.path.exists(file_path):
        print(f"❌ 错误：找不到文件 {file_path}")
        return

    # 检查是否已有表头
    with open(file_path, 'r', encoding='utf-8') as f:
        first_line = f.readline().strip()
        expected_header = ",".join(columns)
        if first_line == expected_header:
            print(f"⚠️  跳过：{filename}.csv 已经有表头了，无需重复添加。")
            return

    print(f"🔨 正在给 {filename}.csv 焊死表头...")
    
    try:
        header_line = ",".join(columns) + "\n"
        with open(temp_path, 'w', encoding='utf-8') as f_new:
            f_new.write(header_line) # 写入表头
            with open(file_path, 'r', encoding='utf-8') as f_old:
                shutil.copyfileobj(f_old, f_new) # 写入数据
        
        # 替换文件
        os.remove(file_path)
        os.rename(temp_path, file_path)
        print(f"✅ {filename}.csv 处理完毕！")
        
    except Exception as e:
        print(f"❌ 处理 {filename} 失败: {e}")
        if os.path.exists(temp_path):
            os.remove(temp_path)

if __name__ == "__main__":
    print("="*50)
    print(f"🚀 开始执行物理写入，数据目录：{DATA_DIR}")
    print("="*50)
    
    # 检查目录是否存在
    if not os.path.exists(DATA_DIR):
        print(f"❌ 致命错误：目录 {DATA_DIR} 不存在！请检查路径！")
        exit(1)

    for name, cols in DATA_SCHEMA.items():
        force_add_header(name, cols)
        
    print("\n🎉 所有文件处理完成！")
