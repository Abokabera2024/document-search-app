"""
مساعد لتصدير النتائج بصيغ مختلفة
"""
import json
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

class ExportHelper:
    """مساعد لتصدير النتائج"""
    
    def __init__(self):
        self.exports_folder = 'exports'
        os.makedirs(self.exports_folder, exist_ok=True)
    
    def export_to_json(self, data, filename=None):
        """تصدير البيانات إلى JSON"""
        if not filename:
            filename = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        filepath = os.path.join(self.exports_folder, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return filepath
    
    def export_search_results_to_excel(self, results, query, filename=None):
        """تصدير نتائج البحث إلى Excel"""
        if not filename:
            filename = f"search_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = os.path.join(self.exports_folder, filename)
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Search Results"
        
        # تنسيق العنوان
        title_font = Font(size=16, bold=True, color="FFFFFF")
        title_fill = PatternFill(start_color="667EEA", end_color="667EEA", fill_type="solid")
        
        # العنوان
        ws['A1'] = f'نتائج البحث عن: {query}'
        ws['A1'].font = title_font
        ws['A1'].fill = title_fill
        ws.merge_cells('A1:D1')
        ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 30
        
        # معلومات إضافية
        ws['A2'] = f'التاريخ: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
        ws['A2'].font = Font(size=10, italic=True)
        ws.merge_cells('A2:D2')
        
        # رأس الجدول
        headers = ['#', 'النص', 'درجة التطابق', 'المصدر']
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="764BA2", end_color="764BA2", fill_type="solid")
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # البيانات
        for idx, result in enumerate(results, 1):
            ws.cell(row=idx+4, column=1).value = idx
            ws.cell(row=idx+4, column=2).value = result.get('text', '')
            ws.cell(row=idx+4, column=3).value = f"{result.get('score', 0) * 100:.1f}%"
            
            metadata = result.get('metadata', {})
            source = metadata.get('filename', 'N/A')
            ws.cell(row=idx+4, column=4).value = source
        
        # تعديل عرض الأعمدة
        ws.column_dimensions['A'].width = 5
        ws.column_dimensions['B'].width = 60
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 25
        
        # حفظ الملف
        wb.save(filepath)
        
        return filepath
    
    def export_search_results_to_pdf(self, results, query, filename=None):
        """تصدير نتائج البحث إلى PDF"""
        if not filename:
            filename = f"search_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        filepath = os.path.join(self.exports_folder, filename)
        
        # إنشاء المستند
        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # العناصر
        elements = []
        
        # الأنماط
        styles = getSampleStyleSheet()
        
        # عنوان
        title_text = f'Search Results for: {query}'
        title = Paragraph(title_text, styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.2*inch))
        
        # معلومات
        info_text = f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}<br/>Total Results: {len(results)}'
        info = Paragraph(info_text, styles['Normal'])
        elements.append(info)
        elements.append(Spacer(1, 0.3*inch))
        
        # النتائج
        for idx, result in enumerate(results, 1):
            # رقم النتيجة
            result_title = Paragraph(
                f'<b>Result #{idx} - Match: {result.get("score", 0) * 100:.1f}%</b>',
                styles['Heading2']
            )
            elements.append(result_title)
            elements.append(Spacer(1, 0.1*inch))
            
            # النص
            text = result.get('text', '')
            if len(text) > 500:
                text = text[:500] + '...'
            
            text_para = Paragraph(text, styles['Normal'])
            elements.append(text_para)
            
            # المصدر
            metadata = result.get('metadata', {})
            source = metadata.get('filename', 'N/A')
            source_para = Paragraph(f'<i>Source: {source}</i>', styles['Normal'])
            elements.append(source_para)
            elements.append(Spacer(1, 0.2*inch))
        
        # بناء المستند
        doc.build(elements)
        
        return filepath
    
    def export_chat_history_to_pdf(self, chat_history, filename=None):
        """تصدير سجل المحادثات إلى PDF"""
        if not filename:
            filename = f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        filepath = os.path.join(self.exports_folder, filename)
        
        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        elements = []
        styles = getSampleStyleSheet()
        
        # عنوان
        title = Paragraph('Chat History', styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        # المحادثات
        for chat in chat_history:
            # سؤال المستخدم
            user_q = Paragraph(
                f'<b>User:</b> {chat.get("user_message", "")}',
                styles['Normal']
            )
            elements.append(user_q)
            elements.append(Spacer(1, 0.1*inch))
            
            # رد AI
            ai_resp = Paragraph(
                f'<b>AI:</b> {chat.get("ai_response", "")}',
                styles['Normal']
            )
            elements.append(ai_resp)
            elements.append(Spacer(1, 0.2*inch))
        
        doc.build(elements)
        
        return filepath
