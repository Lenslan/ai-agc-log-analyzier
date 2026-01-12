import pandas as pd
import sys
from pathlib import Path
from openpyxl import load_workbook

def fill_merged_cells(file_path, sheet_name):
    """
    处理合并单元格，用合并单元格的值填充所有被合并的单元格
    """
    wb = load_workbook(file_path, data_only=True)
    ws = wb[sheet_name]
    
    # 获取所有合并单元格的范围
    merged_ranges = []
    if hasattr(ws, 'merged_cells'):
        merged_ranges = list(ws.merged_cells.ranges)
    elif hasattr(ws, 'merged_cells'):
        for merged_range in ws.merged_cells:
            merged_ranges.append(merged_range)
    
    # 读取DataFrame
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
    
    # 处理合并单元格
    for merged_range in merged_ranges:
        min_col, min_row, max_col, max_row = merged_range.bounds
        # 获取左上角单元格的值
        top_left_value = ws.cell(row=min_row, column=min_col).value
        
        # 填充合并单元格范围内的所有单元格
        for row in range(min_row - 1, max_row):
            for col in range(min_col - 1, max_col):
                df.iloc[row, col] = top_left_value
    
    # 尝试自动检测标题行（如果第一行看起来像标题）
    if len(df) > 0:
        df.columns = df.iloc[0]
        df = df[1:].reset_index(drop=True)
    
    return df

def excel_to_text(file_path, output_file=None, sheet_name=None):
    """
    将Excel文件转换为文本格式
    
    Args:
        file_path: Excel文件路径
        output_file: 输出文本文件路径（可选）
        sheet_name: 指定工作表名称（可选，None表示所有工作表）
    """
    try:
        wb = load_workbook(file_path)
        sheet_names = wb.sheetnames
        
        result = []
        
        # 确定要处理的工作表
        sheets_to_process = [sheet_name] if sheet_name else sheet_names
        
        for sheet in sheets_to_process:
            result.append(f"{'='*60}")
            result.append(f"工作表: {sheet}")
            result.append(f"{'='*60}\n")
            
            # 读取工作表数据并处理合并单元格
            df = fill_merged_cells(file_path, sheet)
            
            # 使用前向填充处理剩余的NaN值
            df = df.fillna(method='ffill')
            df = df.fillna(method='bfill')
            df = df.fillna('')
            
            # 转换为文本格式
            # 使用制表符分隔，便于大模型理解
            result.append(df.to_string(index=False))
            result.append("\n")
        
        # 合并所有文本
        full_text = "\n".join(result)
        
        # 输出结果
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(full_text)
            print(f"已将Excel文件转换为文本，保存到: {output_file}")
        else:
            print(full_text)
        
        return full_text
        
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    for item in sys.argv[1:]:
        if not Path(item).exists():
            print(f"错误: 文件不存在: {item}", file=sys.stderr)
            sys.exit(1)
        excel_to_text(item)
