"""
تست‌های Excel Generators
"""
import pytest
import pandas as pd
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock

from app.base_excel_generator import BaseExcelGenerator, ExcelGeneratorFactory, CommonExcelOperations
from app.financial_excel_generator import FinancialExcelGenerator
from app.hr_excel_generator import HRExcelGenerator
from app.general_excel_generator import GeneralExcelGenerator
from app.excel_generator import ExcelGenerator
from app.exceptions import ExcelGenerationError

class TestCommonExcelOperations:
    """تست‌های عملیات مشترک Excel"""
    
    def test_validate_data_structure_list(self):
        """تست اعتبارسنجی ساختار داده لیست"""
        valid_data = [{"name": "John", "age": 30}]
        assert CommonExcelOperations.validate_data_structure(valid_data) == True
        
        invalid_data = []
        assert CommonExcelOperations.validate_data_structure(invalid_data) == False
        
        invalid_data = [1, 2, 3]
        assert CommonExcelOperations.validate_data_structure(invalid_data) == False
    
    def test_validate_data_structure_dict(self):
        """تست اعتبارسنجی ساختار داده دیکشنری"""
        valid_data = {"data": [{"name": "John", "age": 30}]}
        assert CommonExcelOperations.validate_data_structure(valid_data) == True
        
        invalid_data = {"data": []}
        assert CommonExcelOperations.validate_data_structure(invalid_data) == False
        
        invalid_data = {"other": "value"}
        assert CommonExcelOperations.validate_data_structure(invalid_data) == False
    
    def test_extract_settings(self):
        """تست استخراج تنظیمات"""
        data = {"settings": {"font_family": "Arial", "rtl": True}}
        settings = CommonExcelOperations.extract_settings(data)
        
        assert settings["font_family"] == "Arial"
        assert settings["rtl"] == True
    
    def test_extract_settings_default(self):
        """تست استخراج تنظیمات پیش‌فرض"""
        data = [{"name": "John"}]
        settings = CommonExcelOperations.extract_settings(data)
        
        from app.config import Config
        assert settings == Config.DEFAULT_FONT_SETTINGS
    
    def test_extract_actual_data_list(self):
        """تست استخراج داده واقعی از لیست"""
        data = [{"name": "John", "age": 30}]
        actual_data = CommonExcelOperations.extract_actual_data(data)
        
        assert actual_data == [{"name": "John", "age": 30}]
    
    def test_extract_actual_data_dict(self):
        """تست استخراج داده واقعی از دیکشنری"""
        data = {"data": [{"name": "John", "age": 30}]}
        actual_data = CommonExcelOperations.extract_actual_data(data)
        
        assert actual_data == [{"name": "John", "age": 30}]
    
    def test_detect_data_type_financial(self):
        """تست تشخیص نوع داده مالی"""
        df = pd.DataFrame([{"amount": 1000, "transaction_id": "TXN001"}])
        data_type = CommonExcelOperations.detect_data_type(df)
        
        assert data_type == "financial"
    
    def test_detect_data_type_hr(self):
        """تست تشخیص نوع داده HR"""
        df = pd.DataFrame([{"age": 30, "salary": 50000}])
        data_type = CommonExcelOperations.detect_data_type(df)
        
        assert data_type == "hr"
    
    def test_detect_data_type_general(self):
        """تست تشخیص نوع داده عمومی"""
        df = pd.DataFrame([{"name": "John", "city": "Tehran"}])
        data_type = CommonExcelOperations.detect_data_type(df)
        
        assert data_type == "general"
    
    def test_apply_rtl_settings(self):
        """تست اعمال تنظیمات RTL"""
        settings = {"rtl": True, "font_family": "Arial", "language": "en"}
        updated_settings = CommonExcelOperations.apply_rtl_settings(settings)
        
        assert updated_settings["language"] == "fa"
        assert updated_settings["font_family"] == "B Nazanin"
        assert updated_settings["rtl"] == True

class TestExcelGeneratorFactory:
    """تست‌های Excel Generator Factory"""
    
    def test_create_financial_generator(self):
        """تست ایجاد generator مالی"""
        generator = ExcelGeneratorFactory.create_generator("financial")
        
        assert isinstance(generator, FinancialExcelGenerator)
    
    def test_create_hr_generator(self):
        """تست ایجاد generator HR"""
        generator = ExcelGeneratorFactory.create_generator("hr")
        
        assert isinstance(generator, HRExcelGenerator)
    
    def test_create_general_generator(self):
        """تست ایجاد generator عمومی"""
        generator = ExcelGeneratorFactory.create_generator("general")
        
        assert isinstance(generator, GeneralExcelGenerator)
    
    def test_create_generator_with_settings(self):
        """تست ایجاد generator با تنظیمات"""
        settings = {"font_family": "Arial", "rtl": True}
        generator = ExcelGeneratorFactory.create_generator("financial", settings)
        
        assert isinstance(generator, FinancialExcelGenerator)
        assert generator.settings["font_family"] == "Arial"

class TestFinancialExcelGenerator:
    """تست‌های Financial Excel Generator"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.generator = FinancialExcelGenerator()
    
    def test_init(self):
        """تست مقداردهی اولیه"""
        assert self.generator.data_type == "financial"
        assert hasattr(self.generator, "formatter")
        assert hasattr(self.generator, "chart_generator")
        assert hasattr(self.generator, "summary_generator")
        assert hasattr(self.generator, "dashboard_generator")
    
    @patch('app.financial_excel_generator.pd.DataFrame')
    @patch('app.financial_excel_generator.DataProcessor')
    def test_create_excel_success(self, mock_data_processor, mock_dataframe):
        """تست ایجاد Excel موفق"""
        # Mock setup
        mock_data_processor.parse_yaml_structure.return_value = (
            {"font_family": "Arial"}, 
            [{"amount": 1000, "department": "Sales"}], 
            None
        )
        mock_df = Mock()
        mock_df.attrs = {}
        mock_dataframe.return_value = mock_df
        
        # Mock workbook and worksheet
        mock_wb = Mock()
        mock_ws = Mock()
        mock_wb.create_sheet.return_value = mock_ws
        self.generator.wb = mock_wb
        
        # Mock formatter
        mock_formatter = Mock()
        self.generator.formatter = mock_formatter
        
        # Mock save method
        with patch.object(self.generator, '_save_file', return_value="/tmp/test.xlsx"):
            result = self.generator.create_excel({"data": [{"amount": 1000}]})
        
        assert result == "/tmp/test.xlsx"
    
    def test_create_salary_ranges(self):
        """تست ایجاد رنج‌های حقوق"""
        salaries = pd.Series([3000000, 8000000, 12000000, 18000000, 25000000])
        ranges = self.generator._create_salary_ranges(salaries)
        
        assert ranges["کمتر از 5 میلیون"] == 1
        assert ranges["5-10 میلیون"] == 1
        assert ranges["10-15 میلیون"] == 1
        assert ranges["15-20 میلیون"] == 1
        assert ranges["بیش از 20 میلیون"] == 1
    
    def test_create_experience_ranges(self):
        """تست ایجاد رنج‌های تجربه"""
        experiences = pd.Series([1, 3, 7, 12])
        ranges = self.generator._create_experience_ranges(experiences)
        
        assert ranges["کمتر از 2 سال"] == 1
        assert ranges["2-5 سال"] == 1
        assert ranges["5-10 سال"] == 1
        assert ranges["بیش از 10 سال"] == 1

class TestHRExcelGenerator:
    """تست‌های HR Excel Generator"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.generator = HRExcelGenerator()
    
    def test_init(self):
        """تست مقداردهی اولیه"""
        assert self.generator.data_type == "hr"
        assert hasattr(self.generator, "formatter")
        assert hasattr(self.generator, "chart_generator")
    
    @patch('app.hr_excel_generator.pd.DataFrame')
    @patch('app.hr_excel_generator.DataProcessor')
    def test_create_excel_success(self, mock_data_processor, mock_dataframe):
        """تست ایجاد Excel موفق"""
        # Mock setup
        mock_data_processor.parse_yaml_structure.return_value = (
            {"font_family": "Arial"}, 
            [{"age": 30, "salary": 50000}], 
            None
        )
        mock_df = Mock()
        mock_df.attrs = {}
        mock_dataframe.return_value = mock_df
        
        # Mock workbook and worksheet
        mock_wb = Mock()
        mock_ws = Mock()
        mock_wb.create_sheet.return_value = mock_ws
        self.generator.wb = mock_wb
        
        # Mock formatter
        mock_formatter = Mock()
        self.generator.formatter = mock_formatter
        
        # Mock save method
        with patch.object(self.generator, '_save_file', return_value="/tmp/test.xlsx"):
            result = self.generator.create_excel({"data": [{"age": 30}]})
        
        assert result == "/tmp/test.xlsx"

class TestGeneralExcelGenerator:
    """تست‌های General Excel Generator"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.generator = GeneralExcelGenerator()
    
    def test_init(self):
        """تست مقداردهی اولیه"""
        assert self.generator.data_type == "general"
        assert hasattr(self.generator, "formatter")
        assert hasattr(self.generator, "chart_generator")
    
    @patch('app.general_excel_generator.pd.DataFrame')
    @patch('app.general_excel_generator.DataProcessor')
    def test_create_excel_success(self, mock_data_processor, mock_dataframe):
        """تست ایجاد Excel موفق"""
        # Mock setup
        mock_data_processor.parse_yaml_structure.return_value = (
            {"font_family": "Arial"}, 
            [{"name": "John", "city": "Tehran"}], 
            None
        )
        mock_df = Mock()
        mock_df.attrs = {}
        mock_df.select_dtypes.return_value.columns = ["numeric_col"]
        mock_dataframe.return_value = mock_df
        
        # Mock workbook and worksheet
        mock_wb = Mock()
        mock_ws = Mock()
        mock_wb.create_sheet.return_value = mock_ws
        self.generator.wb = mock_wb
        
        # Mock formatter
        mock_formatter = Mock()
        self.generator.formatter = mock_formatter
        
        # Mock save method
        with patch.object(self.generator, '_save_file', return_value="/tmp/test.xlsx"):
            result = self.generator.create_excel({"data": [{"name": "John"}]})
        
        assert result == "/tmp/test.xlsx"

class TestExcelGenerator:
    """تست‌های Excel Generator اصلی"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.generator = ExcelGenerator()
    
    def test_init(self):
        """تست مقداردهی اولیه"""
        assert hasattr(self.generator, "factory")
        assert hasattr(self.generator, "common_ops")
        assert isinstance(self.generator.factory, ExcelGeneratorFactory)
        assert isinstance(self.generator.common_ops, CommonExcelOperations)
    
    @patch('app.excel_generator.ExcelGeneratorFactory')
    def test_create_excel_success(self, mock_factory):
        """تست ایجاد Excel موفق"""
        # Mock setup
        mock_generator_instance = Mock()
        mock_generator_instance.create_excel.return_value = "/tmp/test.xlsx"
        mock_factory.return_value.create_generator.return_value = mock_generator_instance
        
        # Mock common operations
        with patch.object(self.generator.common_ops, 'validate_data_structure', return_value=True), \
             patch.object(self.generator.common_ops, 'extract_settings', return_value={}), \
             patch.object(self.generator.common_ops, 'apply_rtl_settings', return_value={}), \
             patch.object(self.generator.common_ops, 'extract_actual_data', return_value=[]), \
             patch.object(self.generator.common_ops, 'detect_data_type', return_value="financial"):
            
            result = self.generator.create_excel({"data": [{"amount": 1000}]})
        
        assert result == "/tmp/test.xlsx"
        mock_generator_instance.create_excel.assert_called_once()
    
    @patch('app.excel_generator.ExcelGeneratorFactory')
    def test_create_excel_invalid_data(self, mock_factory):
        """تست ایجاد Excel با داده نامعتبر"""
        # Mock common operations
        with patch.object(self.generator.common_ops, 'validate_data_structure', return_value=False):
            
            with pytest.raises(ExcelGenerationError):
                self.generator.create_excel({"invalid": "data"})
    
    @patch('app.excel_generator.ExcelGeneratorFactory')
    def test_create_excel_generation_error(self, mock_factory):
        """تست خطای تولید Excel"""
        # Mock setup
        mock_generator_instance = Mock()
        mock_generator_instance.create_excel.side_effect = Exception("Generation failed")
        mock_factory.return_value.create_generator.return_value = mock_generator_instance
        
        # Mock common operations
        with patch.object(self.generator.common_ops, 'validate_data_structure', return_value=True), \
             patch.object(self.generator.common_ops, 'extract_settings', return_value={}), \
             patch.object(self.generator.common_ops, 'apply_rtl_settings', return_value={}), \
             patch.object(self.generator.common_ops, 'extract_actual_data', return_value=[]), \
             patch.object(self.generator.common_ops, 'detect_data_type', return_value="financial"):
            
            with pytest.raises(ExcelGenerationError):
                self.generator.create_excel({"data": [{"amount": 1000}]})

if __name__ == "__main__":
    pytest.main([__file__])
