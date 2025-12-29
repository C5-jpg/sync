#!/bin/bash

################################################################################
# 数据文件一键迁移脚本
# 功能：从源位置复制数据文件到目标GitHub仓库的data目录
# 作者：Heke
# 创建时间：2025-12-29
################################################################################

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

################################################################################
# 配置区域
################################################################################

# 源数据位置（包含数据文件的目录）
SOURCE_DIR="/mnt/drive2/heke/zhihurec_datascience/data"

# 目标位置（GitHub仓库的data目录）
TARGET_DIR="$HOME/data-science/zhihurec_datascience/data"

# 需要迁移的文件列表
FILES=(
    "00_all_data_preview_top10.csv"
    "info_answer.csv"
    "info_author.csv"
    "info_question.csv"
    "info_token.csv"
    "info_topic.csv"
    "info_user.csv"
    "inter_impression.csv"
    "inter_query.csv"
    "README_THU.md"
)

################################################################################
# 辅助函数
################################################################################

# 打印带颜色的信息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 打印进度条
print_progress() {
    local current=$1
    local total=$2
    local percent=$((current * 100 / total))
    local filled=$((percent / 2))
    local empty=$((50 - filled))
    
    printf "\r["
    printf "%${filled}s" | tr ' ' '='
    printf "%${empty}s" | tr ' ' ' '
    printf "] %d%% (%d/%d)" $percent $current $total
}

################################################################################
# 主流程
################################################################################

print_info "======================================"
print_info "数据文件迁移脚本"
print_info "======================================"
echo ""

# 1. 检查源目录是否存在
print_info "步骤1：检查源目录..."
if [ ! -d "$SOURCE_DIR" ]; then
    print_error "源目录不存在：$SOURCE_DIR"
    print_info "请确认源数据文件的实际位置"
    echo ""
    echo "可能的源位置："
    echo "  1. /mnt/drive2/heke/zhihurec_datascience/data"
    echo "  2. /mnt/drive2/heke/data"
    echo "  3. ~/zhihurec_datascience/data"
    echo ""
    print_info "使用以下命令查找："
    echo "  find ~ -name 'inter_impression.csv' 2>/dev/null"
    exit 1
fi

print_success "源目录存在：$SOURCE_DIR"
echo ""

# 2. 检查目标目录是否存在
print_info "步骤2：检查目标目录..."
if [ ! -d "$TARGET_DIR" ]; then
    print_warning "目标目录不存在，正在创建：$TARGET_DIR"
    mkdir -p "$TARGET_DIR"
    if [ $? -ne 0 ]; then
        print_error "创建目标目录失败"
        exit 1
    fi
fi

print_success "目标目录存在：$TARGET_DIR"
echo ""

# 3. 列出源目录中的文件
print_info "步骤3：列出源目录中的文件..."
ls -lh "$SOURCE_DIR"
echo ""

# 4. 显示迁移计划
print_info "步骤4：迁移计划"
echo "源目录：$SOURCE_DIR"
echo "目标目录：$TARGET_DIR"
echo ""
print_info "将要迁移以下文件："
for file in "${FILES[@]}"; do
    source_file="$SOURCE_DIR/$file"
    if [ -f "$source_file" ]; then
        size=$(ls -lh "$source_file" | awk '{print $5}')
        echo "  ✓ $file ($size)"
    else
        print_warning "  ✗ $file (文件不存在)"
    fi
done
echo ""

# 5. 询问用户确认
print_warning "即将开始迁移，是否继续？(yes/no)"
read -p "> " confirm

if [ "$confirm" != "yes" ]; then
    print_info "迁移已取消"
    exit 0
fi

echo ""

# 6. 开始迁移
print_info "步骤5：开始迁移..."
echo ""

total_files=${#FILES[@]}
current_file=0

success_count=0
failed_count=0
skipped_count=0

for file in "${FILES[@]}"; do
    current_file=$((current_file + 1))
    print_progress $current_file $total_files
    
    source_file="$SOURCE_DIR/$file"
    target_file="$TARGET_DIR/$file"
    
    # 检查源文件是否存在
    if [ ! -f "$source_file" ]; then
        print_warning ""
        print_warning "文件不存在，跳过：$file"
        skipped_count=$((skipped_count + 1))
        continue
    fi
    
    # 检查目标文件是否已存在
    if [ -f "$target_file" ]; then
        print_warning ""
        print_warning "目标文件已存在，是否覆盖？$file"
        read -p "  覆盖? (y/n) [n]: " overwrite
        
        if [ "$overwrite" != "y" ]; then
            print_info "跳过：$file"
            skipped_count=$((skipped_count + 1))
            continue
        fi
    fi
    
    # 复制文件
    cp "$source_file" "$target_file"
    
    # 检查复制是否成功
    if [ $? -eq 0 ]; then
        # 验证文件完整性
        source_size=$(stat -f%z "$source_file" 2>/dev/null || stat -c%s "$source_file" 2>/dev/null)
        target_size=$(stat -f%z "$target_file" 2>/dev/null || stat -c%s "$target_file" 2>/dev/null)
        
        if [ "$source_size" -eq "$target_size" ]; then
            print_success ""
            success_count=$((success_count + 1))
        else
            print_error ""
            print_error "文件大小不匹配：$file"
            failed_count=$((failed_count + 1))
        fi
    else
        print_error ""
        print_error "复制失败：$file"
        failed_count=$((failed_count + 1))
    fi
done

echo ""

# 7. 显示迁移结果
print_info "步骤6：迁移结果"
echo ""
echo "总文件数：$total_files"
echo "成功：$success_count"
echo "失败：$failed_count"
echo "跳过：$skipped_count"
echo ""

# 8. 列出目标目录中的文件
print_info "步骤7：目标目录文件列表"
ls -lh "$TARGET_DIR"
echo ""

# 9. 创建完整性验证脚本
print_info "步骤8：创建数据完整性验证脚本..."
cat > "$TARGET_DIR/verify_data_integrity.sh" << 'VERIFY_EOF'
#!/bin/bash

# 数据完整性验证脚本

echo "=== 数据完整性验证 ==="
echo ""

FILES=(
    "00_all_data_preview_top10.csv"
    "info_answer.csv"
    "info_author.csv"
    "info_question.csv"
    "info_token.csv"
    "info_topic.csv"
    "info_user.csv"
    "inter_impression.csv"
    "inter_query.csv"
    "README_THU.md"
)

DATA_DIR=$(dirname "$0")

for file in "${FILES[@]}"; do
    filepath="$DATA_DIR/$file"
    if [ -f "$filepath" ]; then
        lines=$(wc -l < "$filepath")
        size=$(ls -lh "$filepath" | awk '{print $5}')
        echo "✓ $file"
        echo "  行数: $lines"
        echo "  大小: $size"
        echo ""
    else
        echo "✗ $file (文件不存在)"
        echo ""
    fi
done

echo "=== 验证完成 ==="
VERIFY_EOF

chmod +x "$TARGET_DIR/verify_data_integrity.sh"
print_success "验证脚本已创建：$TARGET_DIR/verify_data_integrity.sh"
echo ""

# 10. 运行完整性验证
print_info "步骤9：运行数据完整性验证..."
echo ""
"$TARGET_DIR/verify_data_integrity.sh"
echo ""

# 11. 完成
print_success "======================================"
print_success "数据迁移完成！"
print_success "======================================"
echo ""
print_info "下一步："
echo "  1. 检查数据完整性：cd $TARGET_DIR && ./verify_data_integrity.sh"
echo "  2. 开始运行分析脚本"
echo "  3. 如有问题，请检查上述错误信息"
echo ""

exit 0
