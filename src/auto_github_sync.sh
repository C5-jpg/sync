#!/bin/bash

# ================= 配置 =================
PROJECT_DIR="/mnt/drive2/heke/zhihurec_datascience"
LOG_FILE="/mnt/drive2/heke/zhihurec_datascience/github_sync.log"
# =======================================

# 进入项目目录
cd $PROJECT_DIR || exit 1

echo "----------------------------------------" >> $LOG_FILE
echo "Start Sync: $(date '+%Y-%m-%d %H:%M:%S')" >> $LOG_FILE

# 1. 检查 git 状态
if [ -d ".git" ]; then
    # 2. 添加所有修改 (因为有 .gitignore，数据会被自动忽略)
    git add . >> $LOG_FILE 2>&1
    
    # 3. 提交 (如果没变化，commit 会提示 nothing to commit，不影响)
    git commit -m "Auto-save: $(date '+%Y-%m-%d %H:%M')" >> $LOG_FILE 2>&1
    
    # 4. 推送到 GitHub (main 分支)
    # 2>&1 把错误信息也写进日志，万一断网了你能看到
    git push origin main >> $LOG_FILE 2>&1
    
    if [ $? -eq 0 ]; then
        echo "✅ Push Success" >> $LOG_FILE
    else
        echo "❌ Push Failed (Check network or conflicts)" >> $LOG_FILE
    fi
else
    echo "❌ Error: Not a git repository!" >> $LOG_FILE
fi
echo "----------------------------------------" >> $LOG_FILE
