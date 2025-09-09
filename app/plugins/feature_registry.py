"""
ثبت و مدیریت فیچرهای جدید به صورت ماژولار
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Callable
import logging
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class FeatureType(Enum):
    """انواع فیچر"""
    CHART = "chart"
    FORMATTER = "formatter"
    VALIDATOR = "validator"
    PROCESSOR = "processor"
    EXPORTER = "exporter"

@dataclass
class FeatureInfo:
    """اطلاعات فیچر"""
    name: str
    version: str
    description: str
    feature_type: FeatureType
    supported_data_types: List[str]
    dependencies: List[str] = None
    config_schema: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []
        if self.config_schema is None:
            self.config_schema = {}

class FeatureInterface(ABC):
    """Interface برای تمام فیچرها"""
    
    @abstractmethod
    def get_info(self) -> FeatureInfo:
        """دریافت اطلاعات فیچر"""
        pass
    
    @abstractmethod
    def can_handle(self, data: Any, settings: Dict[str, Any]) -> bool:
        """بررسی اینکه آیا فیچر می‌تواند داده را پردازش کند"""
        pass
    
    @abstractmethod
    def process(self, data: Any, settings: Dict[str, Any]) -> Any:
        """پردازش داده"""
        pass

class FeatureRegistry:
    """ثبت و مدیریت فیچرها"""
    
    def __init__(self):
        self.features: Dict[str, FeatureInterface] = {}
        self.feature_info: Dict[str, FeatureInfo] = {}
        self._load_builtin_features()
    
    def _load_builtin_features(self):
        """بارگذاری فیچرهای داخلی"""
        # فیچرهای داخلی
        builtin_features = [
            ("financial_charts", self._create_financial_charts_feature()),
            ("hr_charts", self._create_hr_charts_feature()),
            ("rtl_formatter", self._create_rtl_formatter_feature()),
            ("security_validator", self._create_security_validator_feature()),
        ]
        
        for name, feature in builtin_features:
            self.register_feature(name, feature)
    
    def _create_financial_charts_feature(self) -> FeatureInterface:
        """ایجاد فیچر نمودارهای مالی"""
        class FinancialChartsFeature(FeatureInterface):
            def get_info(self):
                return FeatureInfo(
                    name="financial_charts",
                    version="1.0.0",
                    description="نمودارهای مخصوص داده‌های مالی",
                    feature_type=FeatureType.CHART,
                    supported_data_types=["financial"],
                    config_schema={
                        "chart_types": ["income_expense", "department", "monthly"],
                        "colors": {"positive": "28A745", "negative": "DC3545"}
                    }
                )
            
            def can_handle(self, data, settings):
                return "amount" in str(data) or "transaction_id" in str(data)
            
            def process(self, data, settings):
                # منطق ایجاد نمودارهای مالی
                return {"charts": ["income_expense", "department"]}
        
        return FinancialChartsFeature()
    
    def _create_hr_charts_feature(self) -> FeatureInterface:
        """ایجاد فیچر نمودارهای HR"""
        class HRChartsFeature(FeatureInterface):
            def get_info(self):
                return FeatureInfo(
                    name="hr_charts",
                    version="1.0.0",
                    description="نمودارهای مخصوص داده‌های منابع انسانی",
                    feature_type=FeatureType.CHART,
                    supported_data_types=["hr"],
                    config_schema={
                        "chart_types": ["age_distribution", "salary_distribution", "department"],
                        "age_ranges": ["<25", "25-35", "35-45", ">45"]
                    }
                )
            
            def can_handle(self, data, settings):
                return "age" in str(data) and "salary" in str(data)
            
            def process(self, data, settings):
                # منطق ایجاد نمودارهای HR
                return {"charts": ["age_distribution", "salary_distribution"]}
        
        return HRChartsFeature()
    
    def _create_rtl_formatter_feature(self) -> FeatureInterface:
        """ایجاد فیچر فرمت‌کننده RTL"""
        class RTLFormatterFeature(FeatureInterface):
            def get_info(self):
                return FeatureInfo(
                    name="rtl_formatter",
                    version="1.0.0",
                    description="فرمت‌کننده راست به چپ",
                    feature_type=FeatureType.FORMATTER,
                    supported_data_types=["financial", "hr", "general"],
                    config_schema={
                        "font_family": "B Nazanin",
                        "text_direction": "rtl",
                        "alignment": "right"
                    }
                )
            
            def can_handle(self, data, settings):
                return settings.get("rtl", False) or settings.get("language") == "fa"
            
            def process(self, data, settings):
                # منطق فرمت‌بندی RTL
                return {"formatted": True, "direction": "rtl"}
        
        return RTLFormatterFeature()
    
    def _create_security_validator_feature(self) -> FeatureInterface:
        """ایجاد فیچر اعتبارسنجی امنیتی"""
        class SecurityValidatorFeature(FeatureInterface):
            def get_info(self):
                return FeatureInfo(
                    name="security_validator",
                    version="1.0.0",
                    description="اعتبارسنجی امنیتی فایل‌ها",
                    feature_type=FeatureType.VALIDATOR,
                    supported_data_types=["financial", "hr", "general"],
                    config_schema={
                        "max_file_size_mb": 50,
                        "allowed_extensions": [".yaml", ".yml", ".json"],
                        "scan_content": True
                    }
                )
            
            def can_handle(self, data, settings):
                return True  # همیشه فعال
            
            def process(self, data, settings):
                # منطق اعتبارسنجی امنیتی
                return {"validated": True, "security_level": "high"}
        
        return SecurityValidatorFeature()
    
    def register_feature(self, name: str, feature: FeatureInterface):
        """ثبت فیچر جدید"""
        if not isinstance(feature, FeatureInterface):
            raise ValueError("فیچر باید از FeatureInterface ارث‌بری کند")
        
        self.features[name] = feature
        self.feature_info[name] = feature.get_info()
        logger.info(f"فیچر ثبت شد: {name}")
    
    def unregister_feature(self, name: str):
        """حذف فیچر"""
        if name in self.features:
            del self.features[name]
            del self.feature_info[name]
            logger.info(f"فیچر حذف شد: {name}")
    
    def get_feature(self, name: str) -> Optional[FeatureInterface]:
        """دریافت فیچر بر اساس نام"""
        return self.features.get(name)
    
    def get_features_by_type(self, feature_type: FeatureType) -> Dict[str, FeatureInterface]:
        """دریافت فیچرها بر اساس نوع"""
        return {
            name: feature for name, feature in self.features.items()
            if feature.get_info().feature_type == feature_type
        }
    
    def get_features_for_data_type(self, data_type: str) -> Dict[str, FeatureInterface]:
        """دریافت فیچرهای مناسب برای نوع داده"""
        return {
            name: feature for name, feature in self.features.items()
            if data_type in feature.get_info().supported_data_types
        }
    
    def get_available_features(self) -> List[FeatureInfo]:
        """دریافت لیست فیچرهای موجود"""
        return list(self.feature_info.values())
    
    def process_data_with_features(self, data: Any, data_type: str, settings: Dict[str, Any]) -> Dict[str, Any]:
        """پردازش داده با استفاده از فیچرهای مناسب"""
        result = {"original_data": data}
        
        # پیدا کردن فیچرهای مناسب
        suitable_features = self.get_features_for_data_type(data_type)
        
        for name, feature in suitable_features.items():
            if feature.can_handle(data, settings):
                try:
                    feature_result = feature.process(data, settings)
                    result[name] = feature_result
                    logger.info(f"فیچر {name} با موفقیت اجرا شد")
                except Exception as e:
                    logger.error(f"خطا در اجرای فیچر {name}: {e}")
                    result[f"{name}_error"] = str(e)
        
        return result
    
    def validate_feature_dependencies(self, feature_name: str) -> List[str]:
        """اعتبارسنجی وابستگی‌های فیچر"""
        if feature_name not in self.feature_info:
            return [f"فیچر {feature_name} وجود ندارد"]
        
        feature_info = self.feature_info[feature_name]
        missing_dependencies = []
        
        for dependency in feature_info.dependencies:
            if dependency not in self.features:
                missing_dependencies.append(f"وابستگی {dependency} وجود ندارد")
        
        return missing_dependencies

# Global feature registry
feature_registry = FeatureRegistry()

# Decorator برای ثبت فیچر
def register_feature(name: str):
    """Decorator برای ثبت فیچر"""
    def decorator(feature_class):
        feature_instance = feature_class()
        feature_registry.register_feature(name, feature_instance)
        return feature_class
    return decorator
