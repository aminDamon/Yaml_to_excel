"""
تنظیمات مرکزی برنامه
"""
from typing import Dict, Any

class Config:
    """کلاس تنظیمات برنامه"""
    
    # رنگ‌های پیش‌فرض
    DEFAULT_COLORS = {
        'header_bg': '1F4E79',
        'header_text': 'FFFFFF',
        'subheader_bg': '2E86AB',
        'row_alt': 'F8F9FA',
        'border': 'DEE2E6',
        'accent': '6C757D',
        'positive': '28A745',
        'negative': 'DC3545'
    }
    
    # تنظیمات پیش‌فرض فونت
    DEFAULT_FONT_SETTINGS = {
        'font_family': 'Arial',
        'header_font_size': 20,
        'data_font_size': 10,
        'rtl': False,
        'language': 'en'
    }
    
    # نام‌های کوتاه ستون‌ها
    COLUMN_SHORT_NAMES = {
        'fa': {
            'transaction_id': 'شناسه تراکنش',
            'description': 'توضیحات',
            'subcategory': 'زیردسته',
            'reference': 'مرجع',
            'status': 'وضعیت',
            'employee': 'کارمند',
            'experience': 'تجربه',
            'amount': 'مبلغ',
            'category': 'دسته‌بندی',
            'department': 'دپارتمان',
            'date': 'تاریخ',
            'currency': 'واحد پول',
            'account': 'حساب',
            'name': 'نام',
            'age': 'سن',
            'salary': 'حقوق',
            'city': 'شهر',
            'position': 'سمت',
            'education': 'تحصیلات',
            'join_date': 'تاریخ استخدام'
        },
        'en': {
            'transaction_id': 'TXN ID',
            'description': 'Description',
            'subcategory': 'Subcategory',
            'reference': 'Reference',
            'status': 'Status',
            'employee': 'Employee',
            'experience': 'Experience',
            'amount': 'Amount',
            'category': 'Category',
            'department': 'Department',
            'date': 'Date',
            'currency': 'Currency',
            'account': 'Account',
            'name': 'Name',
            'age': 'Age',
            'salary': 'Salary',
            'city': 'City',
            'position': 'Position',
            'education': 'Education',
            'join_date': 'Join Date'
        }
    }
    
    # عناوین بر اساس نوع داده
    TITLES = {
        'fa': {
            'financial': 'گزارش تراکنش‌های مالی',
            'hr': 'گزارش منابع انسانی',
            'general': 'گزارش داده‌ها'
        },
        'en': {
            'financial': 'FINANCIAL TRANSACTIONS REPORT',
            'hr': 'HR REPORT',
            'general': 'DATA REPORT'
        }
    }
    
    # عناوین نمودارها
    CHART_TITLES = {
        'fa': {
            'income_expense': 'توزیع درآمد و هزینه',
            'department': 'عملکرد دپارتمان‌ها',
            'age': 'توزیع سن'
        },
        'en': {
            'income_expense': 'Income vs Expense',
            'department': 'Department Performance',
            'age': 'Age Distribution'
        }
    } 