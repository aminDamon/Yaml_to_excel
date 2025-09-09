"""
مدیریت متمرکز تنظیمات برای ماژولار بودن بهتر
"""
from typing import Dict, Any, Optional, List
import yaml
import json
from pathlib import Path
import logging
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)

class DataType(Enum):
    """انواع داده پشتیبانی شده"""
    FINANCIAL = "financial"
    HR = "hr"
    GENERAL = "general"
    CUSTOM = "custom"

class ChartType(Enum):
    """انواع نمودار پشتیبانی شده"""
    BAR = "bar"
    PIE = "pie"
    LINE = "line"
    SCATTER = "scatter"
    AREA = "area"

@dataclass
class FontConfig:
    """تنظیمات فونت"""
    family: str = "Arial"
    header_size: int = 20
    data_size: int = 12
    rtl_font: str = "B Nazanin"

@dataclass
class ColorConfig:
    """تنظیمات رنگ"""
    header_bg: str = "1F4E79"
    header_text: str = "FFFFFF"
    subheader_bg: str = "2E86AB"
    row_alt: str = "F8F9FA"
    border: str = "DEE2E6"
    positive: str = "28A745"
    negative: str = "DC3545"

@dataclass
class LayoutConfig:
    """تنظیمات layout"""
    default_column_width: int = 18
    min_column_width: int = 5
    max_column_width: int = 60
    default_row_height: int = 25
    min_row_height: int = 12
    max_row_height: int = 80

@dataclass
class SecurityConfig:
    """تنظیمات امنیتی"""
    max_file_size_mb: int = 50
    max_rows: int = 100000
    max_columns: int = 100
    allowed_extensions: List[str] = None
    enable_content_scanning: bool = True
    enable_duplicate_detection: bool = True
    
    def __post_init__(self):
        if self.allowed_extensions is None:
            self.allowed_extensions = ['.yaml', '.yml', '.json', '.csv', '.txt']

@dataclass
class CacheConfig:
    """تنظیمات cache"""
    redis_url: str = "redis://localhost:6379/0"
    default_ttl: int = 3600
    template_ttl: int = 7200
    data_ttl: int = 1800
    max_memory_mb: int = 512

@dataclass
class DatabaseConfig:
    """تنظیمات دیتابیس"""
    url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/fastapi_db"
    max_connections: int = 20
    min_connections: int = 5
    pool_timeout: int = 30
    pool_recycle: int = 3600

@dataclass
class AppConfig:
    """تنظیمات کلی برنامه"""
    font: FontConfig = None
    colors: ColorConfig = None
    layout: LayoutConfig = None
    security: SecurityConfig = None
    cache: CacheConfig = None
    database: DatabaseConfig = None
    
    def __post_init__(self):
        if self.font is None:
            self.font = FontConfig()
        if self.colors is None:
            self.colors = ColorConfig()
        if self.layout is None:
            self.layout = LayoutConfig()
        if self.security is None:
            self.security = SecurityConfig()
        if self.cache is None:
            self.cache = CacheConfig()
        if self.database is None:
            self.database = DatabaseConfig()

class ConfigManager:
    """مدیریت متمرکز تنظیمات"""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or "config.yaml"
        self.config = AppConfig()
        self._load_config()
    
    def _load_config(self):
        """بارگذاری تنظیمات از فایل"""
        config_path = Path(self.config_file)
        
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    if config_path.suffix == '.yaml' or config_path.suffix == '.yml':
                        config_data = yaml.safe_load(f)
                    elif config_path.suffix == '.json':
                        config_data = json.load(f)
                    else:
                        logger.warning(f"فرمت فایل تنظیمات پشتیبانی نمی‌شود: {config_path.suffix}")
                        return
                
                self._update_config_from_dict(config_data)
                logger.info(f"تنظیمات از {config_file} بارگذاری شد")
                
            except Exception as e:
                logger.error(f"خطا در بارگذاری تنظیمات: {e}")
        else:
            logger.info("فایل تنظیمات وجود ندارد، از تنظیمات پیش‌فرض استفاده می‌شود")
            self._save_default_config()
    
    def _update_config_from_dict(self, config_data: Dict[str, Any]):
        """به‌روزرسانی تنظیمات از dictionary"""
        if 'font' in config_data:
            self.config.font = FontConfig(**config_data['font'])
        
        if 'colors' in config_data:
            self.config.colors = ColorConfig(**config_data['colors'])
        
        if 'layout' in config_data:
            self.config.layout = LayoutConfig(**config_data['layout'])
        
        if 'security' in config_data:
            self.config.security = SecurityConfig(**config_data['security'])
        
        if 'cache' in config_data:
            self.config.cache = CacheConfig(**config_data['cache'])
        
        if 'database' in config_data:
            self.config.database = DatabaseConfig(**config_data['database'])
    
    def _save_default_config(self):
        """ذخیره تنظیمات پیش‌فرض"""
        try:
            config_dict = asdict(self.config)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                yaml.dump(config_dict, f, default_flow_style=False, allow_unicode=True)
            
            logger.info(f"تنظیمات پیش‌فرض در {self.config_file} ذخیره شد")
            
        except Exception as e:
            logger.error(f"خطا در ذخیره تنظیمات پیش‌فرض: {e}")
    
    def get_config(self) -> AppConfig:
        """دریافت تنظیمات"""
        return self.config
    
    def update_config(self, section: str, **kwargs):
        """به‌روزرسانی بخشی از تنظیمات"""
        if hasattr(self.config, section):
            section_config = getattr(self.config, section)
            for key, value in kwargs.items():
                if hasattr(section_config, key):
                    setattr(section_config, key, value)
                else:
                    logger.warning(f"کلید {key} در بخش {section} وجود ندارد")
        else:
            logger.warning(f"بخش {section} وجود ندارد")
    
    def save_config(self):
        """ذخیره تنظیمات"""
        try:
            config_dict = asdict(self.config)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                yaml.dump(config_dict, f, default_flow_style=False, allow_unicode=True)
            
            logger.info("تنظیمات ذخیره شد")
            
        except Exception as e:
            logger.error(f"خطا در ذخیره تنظیمات: {e}")
    
    def get_data_type_config(self, data_type: DataType) -> Dict[str, Any]:
        """دریافت تنظیمات مخصوص نوع داده"""
        base_config = {
            "font": asdict(self.config.font),
            "colors": asdict(self.config.colors),
            "layout": asdict(self.config.layout)
        }
        
        # تنظیمات خاص هر نوع داده
        if data_type == DataType.FINANCIAL:
            base_config.update({
                "chart_types": ["income_expense", "department", "monthly"],
                "default_charts": ["income_expense", "department"],
                "special_formatting": {
                    "amount_column": True,
                    "currency_format": True,
                    "positive_negative_colors": True
                }
            })
        
        elif data_type == DataType.HR:
            base_config.update({
                "chart_types": ["age_distribution", "salary_distribution", "department"],
                "default_charts": ["age_distribution", "department"],
                "special_formatting": {
                    "age_ranges": True,
                    "salary_ranges": True,
                    "experience_levels": True
                }
            })
        
        elif data_type == DataType.GENERAL:
            base_config.update({
                "chart_types": ["bar", "pie", "line"],
                "default_charts": ["bar"],
                "special_formatting": {
                    "auto_detect_numeric": True,
                    "auto_detect_categorical": True
                }
            })
        
        return base_config
    
    def validate_config(self) -> List[str]:
        """اعتبارسنجی تنظیمات"""
        errors = []
        
        # اعتبارسنجی فونت
        if self.config.font.header_size < 8 or self.config.font.header_size > 72:
            errors.append("اندازه فونت header باید بین 8 و 72 باشد")
        
        if self.config.font.data_size < 6 or self.config.font.data_size > 48:
            errors.append("اندازه فونت data باید بین 6 و 48 باشد")
        
        # اعتبارسنجی امنیت
        if self.config.security.max_file_size_mb < 1 or self.config.security.max_file_size_mb > 1000:
            errors.append("حداکثر اندازه فایل باید بین 1 و 1000 MB باشد")
        
        if self.config.security.max_rows < 100 or self.config.security.max_rows > 1000000:
            errors.append("حداکثر تعداد ردیف باید بین 100 و 1000000 باشد")
        
        # اعتبارسنجی cache
        if self.config.cache.default_ttl < 60 or self.config.cache.default_ttl > 86400:
            errors.append("TTL cache باید بین 60 و 86400 ثانیه باشد")
        
        return errors

# Global config manager
config_manager = ConfigManager()
