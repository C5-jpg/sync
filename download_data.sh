#!/bin/bash

# 确保进入数据目录
mkdir -p data
cd data

echo "开始下载 ZhihuRec 数据集..."

# 1. Answer (回答信息) - 核心文件
echo "Downloading info_answer.csv.gz..."
wget -O info_answer.csv.gz "https://cloud.tsinghua.edu.cn/seafhttp/files/8645fbae-c3bf-4a5a-9f43-58be4eb11dd9/info_answer.csv.gz"

# 2. Query (搜索记录)
echo "Downloading inter_query.csv.gz..."
wget -O inter_query.csv.gz "https://cloud.tsinghua.edu.cn/seafhttp/files/faa53fb2-34d6-47b0-9e9b-92a51b9cd90f/inter_query.csv.gz"

# 3. Impression (曝光日志) - 最大文件
echo "Downloading inter_impression.csv.gz..."
wget -O inter_impression.csv.gz "https://cloud.tsinghua.edu.cn/seafhttp/files/7cd8f13b-2dd5-4e75-935d-de8f220e972c/inter_impression.csv.gz"

# 4. User (用户信息)
echo "Downloading info_user.csv.gz..."
wget -O info_user.csv.gz "https://cloud.tsinghua.edu.cn/seafhttp/files/afda62c3-df44-4162-aa26-c8978f5b7fe3/info_user.csv.gz"

# 5. Topic (话题信息)
echo "Downloading info_topic.csv.gz..."
wget -O info_topic.csv.gz "https://cloud.tsinghua.edu.cn/seafhttp/files/eb524f11-9c61-4931-b607-a4c09a913b88/info_topic.csv.gz"

# 6. Token (词向量/Token信息)
echo "Downloading info_token.csv.gz..."
wget -O info_token.csv.gz "https://cloud.tsinghua.edu.cn/seafhttp/files/25642adb-e15d-4821-a787-cbbbcaef9916/info_token.csv.gz"

# 7. Question (问题信息)
echo "Downloading info_question.csv.gz..."
wget -O info_question.csv.gz "https://cloud.tsinghua.edu.cn/seafhttp/files/e307ef25-5ba9-4d40-841d-6271495ff6e5/info_question.csv.gz"

# 8. Author (作者信息)
echo "Downloading info_author.csv.gz..."
wget -O info_author.csv.gz "https://cloud.tsinghua.edu.cn/seafhttp/files/304acb2d-800c-4421-94c1-600f1aa999c9/info_author.csv.gz"

# 9. README (说明文档)
echo "Downloading README.md..."
wget -O README_THU.md "https://cloud.tsinghua.edu.cn/seafhttp/files/fdf447d9-022b-4fef-959e-3df9baed8bf4/README.md"

echo "所有文件下载完成！"
