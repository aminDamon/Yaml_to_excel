"""
سیستم Plugin برای اضافه کردن فیچرهای جدید به صورت ماژولار
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import importlib
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class PluginInterface(ABC):
    """Interface برای تمام plugin ها"""
    
    @abstractmethod
    def get_name(self) -> str:
        """نام plugin"""
        pass
    
    @abstractmethod
    def get_version(self) -> str:
        """نسخه plugin"""
        pass
    
    @abstractmethod
    def get_supported_data_types(self) -> List[str]:
        """نوع داده‌های پشتیبانی شده"""
        pass
    
    @abstractmethod
    def can_handle(self, data: Any) -> bool:
        """بررسی اینکه آیا plugin می‌تواند داده را پردازش کند"""
        pass
    
    @abstractmethod
    def process_data(self, data: Any, settings: Dict[str, Any]) -> Any:
        """پردازش داده"""
        pass
    
    @abstractmethod
    def get_chart_types(self) -> List[str]:
        """نوع نمودارهای پشتیبانی شده"""
        pass
    
    @abstractmethod
    def create_chart(self, data: Any, chart_type: str, settings: Dict[str, Any]) -> Any:
        """ایجاد نمودار"""
        pass

class PluginManager:
    """مدیریت plugin ها"""
    
    def __init__(self, plugins_dir: str = "plugins"):
        self.plugins_dir = plugins_dir
        self.plugins: Dict[str, PluginInterface] = {}
        self._load_plugins()
    
    def _load_plugins(self):
        """بارگذاری plugin ها"""
        plugins_path = Path(self.plugins_dir)
        if not plugins_path.exists():
            logger.warning(f"مسیر plugin ها وجود ندارد: {plugins_path}")
            return
        
        for plugin_file in plugins_path.glob("*.py"):
            if plugin_file.name.startswith("__"):
                continue
            
            try:
                module_name = f"{self.plugins_dir}.{plugin_file.stem}"
                module = importlib.import_module(module_name)
                
                # پیدا کردن کلاس plugin
                for attr_name in dir(module):
                    attr = getattr(module, attr_name)
                    if (isinstance(attr, type) and 
                        issubclass(attr, PluginInterface) and 
                        attr != PluginInterface):
                        
                        plugin_instance = attr()
                        self.plugins[plugin_instance.get_name()] = plugin_instance
                        logger.info(f"Plugin بارگذاری شد: {plugin_instance.get_name()}")
                        
            except Exception as e:
                logger.error(f"خطا در بارگذاری plugin {plugin_file}: {e}")
    
    def get_plugin_for_data(self, data: Any) -> Optional[PluginInterface]:
        """دریافت plugin مناسب برای داده"""
        for plugin in self.plugins.values():
            if plugin.can_handle(data):
                return plugin
        return None
    
    def get_plugin_by_name(self, name: str) -> Optional[PluginInterface]:
        """دریافت plugin بر اساس نام"""
        return self.plugins.get(name)
    
    def get_all_plugins(self) -> Dict[str, PluginInterface]:
        """دریافت تمام plugin ها"""
        return self.plugins.copy()
    
    def reload_plugins(self):
        """بارگذاری مجدد plugin ها"""
        self.plugins.clear()
        self._load_plugins()
    
    def get_plugin_info(self) -> List[Dict[str, Any]]:
        """دریافت اطلاعات plugin ها"""
        return [
            {
                "name": plugin.get_name(),
                "version": plugin.get_version(),
                "supported_data_types": plugin.get_supported_data_types(),
                "chart_types": plugin.get_chart_types()
            }
            for plugin in self.plugins.values()
        ]

class PluginRegistry:
    """ثبت plugin ها"""
    
    def __init__(self):
        self.registered_plugins: Dict[str, type] = {}
    
    def register(self, name: str, plugin_class: type):
        """ثبت plugin"""
        if not issubclass(plugin_class, PluginInterface):
            raise ValueError(f"Plugin باید از PluginInterface ارث‌بری کند")
        
        self.registered_plugins[name] = plugin_class
        logger.info(f"Plugin ثبت شد: {name}")
    
    def unregister(self, name: str):
        """حذف plugin"""
        if name in self.registered_plugins:
            del self.registered_plugins[name]
            logger.info(f"Plugin حذف شد: {name}")
    
    def get_registered_plugins(self) -> Dict[str, type]:
        """دریافت plugin های ثبت شده"""
        return self.registered_plugins.copy()

# Global instances
plugin_manager = PluginManager()
plugin_registry = PluginRegistry()

# Decorator برای ثبت plugin
def register_plugin(name: str):
    """Decorator برای ثبت plugin"""
    def decorator(plugin_class):
        plugin_registry.register(name, plugin_class)
        return plugin_class
    return decorator
