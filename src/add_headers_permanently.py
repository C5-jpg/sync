import os
import shutil

# ==========================================
# 1. 定义完全正确的表头 (Schema)
# ==========================================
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

DATA_DIR = "../data"  # 数据目录

def add_header_to_file(filename, columns):
    file_path = os.path.join(DATA_DIR, f"{filename}.csv")
    temp_path = os.path.join(DATA_DIR, f"{filename}_temp.csv")
    
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return

    print(f"🔄 正在处理: {filename}.csv ...")
    
    # 构造表头字符串 (用逗号连接，末尾加换行符)
    header_line = ",".join(columns) + "\n"
    
    # 检查文件是否已经有表头 (防止重复添加)
    with open(file_path, 'r', encoding='utf-8') as f_old:
        first_line = f_old.readline().strip()
        # 如果第一行已经是 user_id,answer_id... 说明之前加过了
        if first_line == ",".join(columns):
            print(f"⚠️  跳过: {filename}.csv 似乎已经有表头了。")
            return

    # === 核心操作：流式写入 (不占用内存) ===
    try:
        with open(temp_path, 'w', encoding='utf-8') as f_new:
            # 1. 先写入表头
            f_new.write(header_line)
            
            # 2. 再把旧文件的内容搬运过来
            with open(file_path, 'r', encoding='utf-8') as f_old:
                # 使用 shutil.copyfileobj 高效传输大文件
                shutil.copyfileobj(f_old, f_new)
        
        # 3. 用新文件替换旧文件
        os.remove(file_path)
        os.rename(temp_path, file_path)
        print(f"✅ 成功: {filename}.csv 已永久添加表头！")
        
    except Exception as e:
        print(f"❌ 处理 {filename} 时出错: {e}")
        if os.path.exists(temp_path):
            os.remove(temp_path)

if __name__ == "__main__":
    print("🚀 开始向硬盘文件写入表头...")
    # 遍历字典，逐个处理
    for name, cols in DATA_SCHEMA.items():
        add_header_to_file(name, cols)
    print("🎉 所有操作完成！")