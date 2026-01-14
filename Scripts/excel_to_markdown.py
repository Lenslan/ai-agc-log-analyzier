import pandas as pd
import sys
import argparse
from pathlib import Path
from openpyxl import load_workbook

def fill_merged_cells(file_path, sheet_name):
    """
    处理合并单元格，用合并单元格的值填充所有被合并的单元格
    """
    wb = load_workbook(file_path, data_only=True)
    ws = wb[sheet_name]
    
    merged_ranges = []
    if hasattr(ws, 'merged_cells'):
        merged_ranges = list(ws.merged_cells.ranges)
    elif hasattr(ws, 'merged_cells'):
        for merged_range in ws.merged_cells:
            merged_ranges.append(merged_range)
    
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
    
    for merged_range in merged_ranges:
        min_col, min_row, max_col, max_row = merged_range.bounds
        top_left_value = ws.cell(row=min_row, column=min_col).value
        
        for row in range(min_row - 1, max_row):
            for col in range(min_col - 1, max_col):
                df.iloc[row, col] = top_left_value
    
    if len(df) > 0:
        df.columns = df.iloc[0]
        df = df[1:].reset_index(drop=True)
    
    return df

def dataframe_to_markdown(df):
    """
    将DataFrame转换为Markdown表格格式
    """
    if df.empty:
        return "*表格为空*"
    
    markdown = []
    
    # 表头
    headers = [str(col) for col in df.columns]
    markdown.append("| " + " | ".join(headers) + " |")
    
    # 分隔线
    markdown.append("| " + " | ".join(["---"] * len(headers)) + " |")
    
    # 数据行
    for _, row in df.iterrows():
        values = [str(val) if pd.notna(val) else "" for val in row.values]
        markdown.append("| " + " | ".join(values) + " |")
    
    return "\n".join(markdown)

def excel_to_markdown(file_path, output_file=None, sheet_name=None):
    """
    将Excel文件转换为Markdown格式
    
    Args:
        file_path: Excel文件路径
        output_file: 输出Markdown文件路径（可选）
        sheet_name: 指定工作表名称（可选，None表示所有工作表）
    """
    try:
        wb = load_workbook(file_path)
        sheet_names = wb.sheetnames
        
        result = []
        
        sheets_to_process = [sheet_name] if sheet_name else sheet_names
        
        for sheet in sheets_to_process:
            result.append(f"## {sheet}\n")
            
            df = fill_merged_cells(file_path, sheet)
            
            df = df.fillna(method='ffill')
            df = df.fillna(method='bfill')
            df = df.fillna('')
            
            markdown_table = dataframe_to_markdown(df)
            result.append(markdown_table)
            result.append("\n")
        
        full_text = "\n".join(result)
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(full_text)
            print(f"已将Excel文件转换为Markdown，保存到: {output_file}")
        else:
            print(full_text)
        
        return full_text
        
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(
        description='将Excel文件转换为Markdown格式'
    )
    parser.add_argument(
        'excel_file',
        help='Excel文件路径'
    )
    parser.add_argument(
        '-o', '--output',
        help='输出Markdown文件路径（不指定则打印到控制台）'
    )
    parser.add_argument(
        '-s', '--sheet',
        help='指定工作表名称（不指定则处理所有工作表）'
    )
    
    args = parser.parse_args()
    
    if not Path(args.excel_file).exists():
        print(f"错误: 文件不存在: {args.excel_file}", file=sys.stderr)
        sys.exit(1)
    
    excel_to_markdown(args.excel_file, args.output, args.sheet)

if __name__ == '__main__':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    main()
