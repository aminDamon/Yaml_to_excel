"""
تست‌های Database Connection Pool
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import time

from app.database_pool import (
    DatabaseConfig, DatabaseConnectionPool, AsyncDatabaseConnectionPool, DatabaseManager
)

class TestDatabaseConfig:
    """تست‌های Database Config"""
    
    def test_default_config(self):
        """تست تنظیمات پیش‌فرض"""
        config = DatabaseConfig(url="postgresql://test")
        
        assert config.url == "postgresql://test"
        assert config.max_connections == 20
        assert config.min_connections == 5
        assert config.pool_timeout == 30
        assert config.pool_recycle == 3600
        assert config.pool_pre_ping == True
        assert config.echo == False
    
    def test_custom_config(self):
        """تست تنظیمات سفارشی"""
        config = DatabaseConfig(
            url="postgresql://custom",
            max_connections=50,
            min_connections=10,
            pool_timeout=60,
            pool_recycle=7200,
            pool_pre_ping=False,
            echo=True
        )
        
        assert config.url == "postgresql://custom"
        assert config.max_connections == 50
        assert config.min_connections == 10
        assert config.pool_timeout == 60
        assert config.pool_recycle == 7200
        assert config.pool_pre_ping == False
        assert config.echo == True

class TestDatabaseConnectionPool:
    """تست‌های Database Connection Pool"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.config = DatabaseConfig(
            url="postgresql://test:test@localhost:5432/testdb",
            max_connections=5,
            min_connections=2
        )
    
    @patch('app.database_pool.create_engine')
    @patch('app.database_pool.sessionmaker')
    def test_initialize_engine(self, mock_sessionmaker, mock_create_engine):
        """تست راه‌اندازی engine"""
        mock_engine = Mock()
        mock_create_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_sessionmaker.return_value = mock_session_factory
        
        pool = DatabaseConnectionPool(self.config)
        
        assert pool.engine == mock_engine
        assert pool.session_factory == mock_session_factory
        mock_create_engine.assert_called_once()
    
    @patch('app.database_pool.create_engine')
    @patch('app.database_pool.sessionmaker')
    @pytest.mark.asyncio
    async def test_get_session(self, mock_sessionmaker, mock_create_engine):
        """تست دریافت session"""
        mock_engine = Mock()
        mock_create_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_session = Mock()
        mock_session_factory.return_value = mock_session
        mock_sessionmaker.return_value = mock_session_factory
        
        pool = DatabaseConnectionPool(self.config)
        
        async with pool.get_session() as session:
            assert session == mock_session
        
        # بررسی آمار
        stats = pool.get_pool_status()
        assert "pool_size" in stats
        assert "checked_in" in stats
        assert "checked_out" in stats
    
    @patch('app.database_pool.create_engine')
    @patch('app.database_pool.sessionmaker')
    @pytest.mark.asyncio
    async def test_execute_query(self, mock_sessionmaker, mock_create_engine):
        """تست اجرای query"""
        mock_engine = Mock()
        mock_create_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_session = Mock()
        mock_result = Mock()
        mock_result.__iter__ = Mock(return_value=iter([{"id": 1, "name": "test"}]))
        mock_session.execute.return_value = mock_result
        mock_session_factory.return_value = mock_session
        mock_sessionmaker.return_value = mock_session_factory
        
        pool = DatabaseConnectionPool(self.config)
        
        result = await pool.execute_query("SELECT * FROM test", {"param": "value"})
        
        assert result == [{"id": 1, "name": "test"}]
        mock_session.execute.assert_called_once()
    
    @patch('app.database_pool.create_engine')
    @patch('app.database_pool.sessionmaker')
    @pytest.mark.asyncio
    async def test_execute_scalar(self, mock_sessionmaker, mock_create_engine):
        """تست اجرای scalar query"""
        mock_engine = Mock()
        mock_create_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_session = Mock()
        mock_result = Mock()
        mock_result.scalar.return_value = 42
        mock_session.execute.return_value = mock_result
        mock_session_factory.return_value = mock_session
        mock_sessionmaker.return_value = mock_session_factory
        
        pool = DatabaseConnectionPool(self.config)
        
        result = await pool.execute_scalar("SELECT COUNT(*) FROM test")
        
        assert result == 42
        mock_session.execute.assert_called_once()
    
    @patch('app.database_pool.create_engine')
    @patch('app.database_pool.sessionmaker')
    @pytest.mark.asyncio
    async def test_health_check_success(self, mock_sessionmaker, mock_create_engine):
        """تست health check موفق"""
        mock_engine = Mock()
        mock_create_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_session = Mock()
        mock_result = Mock()
        mock_result.scalar.return_value = 1
        mock_session.execute.return_value = mock_result
        mock_session_factory.return_value = mock_session
        mock_sessionmaker.return_value = mock_session_factory
        
        pool = DatabaseConnectionPool(self.config)
        
        result = await pool.health_check()
        
        assert result == True
    
    @patch('app.database_pool.create_engine')
    @patch('app.database_pool.sessionmaker')
    @pytest.mark.asyncio
    async def test_health_check_failure(self, mock_sessionmaker, mock_create_engine):
        """تست health check ناموفق"""
        mock_engine = Mock()
        mock_create_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_session = Mock()
        mock_session.execute.side_effect = Exception("Connection failed")
        mock_session_factory.return_value = mock_session
        mock_sessionmaker.return_value = mock_session_factory
        
        pool = DatabaseConnectionPool(self.config)
        
        result = await pool.health_check()
        
        assert result == False
    
    @patch('app.database_pool.create_engine')
    @patch('app.database_pool.sessionmaker')
    def test_get_pool_status(self, mock_sessionmaker, mock_create_engine):
        """تست دریافت وضعیت pool"""
        mock_engine = Mock()
        mock_pool = Mock()
        mock_pool.size.return_value = 5
        mock_pool.checkedin.return_value = 3
        mock_pool.checkedout.return_value = 2
        mock_pool.overflow.return_value = 0
        mock_pool.invalid.return_value = 0
        mock_engine.pool = mock_pool
        mock_create_engine.return_value = mock_engine
        mock_sessionmaker.return_value = Mock()
        
        pool = DatabaseConnectionPool(self.config)
        
        status = pool.get_pool_status()
        
        assert status["pool_size"] == 5
        assert status["checked_in"] == 3
        assert status["checked_out"] == 2
        assert status["overflow"] == 0
        assert status["invalid"] == 0
        assert "stats" in status
    
    @patch('app.database_pool.create_engine')
    @patch('app.database_pool.sessionmaker')
    def test_close(self, mock_sessionmaker, mock_create_engine):
        """تست بستن pool"""
        mock_engine = Mock()
        mock_create_engine.return_value = mock_engine
        mock_sessionmaker.return_value = Mock()
        
        pool = DatabaseConnectionPool(self.config)
        pool.close()
        
        mock_engine.dispose.assert_called_once()

class TestAsyncDatabaseConnectionPool:
    """تست‌های Async Database Connection Pool"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.config = DatabaseConfig(
            url="postgresql://test:test@localhost:5432/testdb",
            max_connections=5,
            min_connections=2
        )
    
    @patch('app.database_pool.create_async_engine')
    @patch('app.database_pool.async_sessionmaker')
    def test_initialize_async_engine(self, mock_async_sessionmaker, mock_create_async_engine):
        """تست راه‌اندازی async engine"""
        mock_engine = Mock()
        mock_create_async_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_async_sessionmaker.return_value = mock_session_factory
        
        pool = AsyncDatabaseConnectionPool(self.config)
        
        assert pool.engine == mock_engine
        assert pool.session_factory == mock_session_factory
        mock_create_async_engine.assert_called_once()
    
    @patch('app.database_pool.create_async_engine')
    @patch('app.database_pool.async_sessionmaker')
    @pytest.mark.asyncio
    async def test_get_async_session(self, mock_async_sessionmaker, mock_create_async_engine):
        """تست دریافت async session"""
        mock_engine = Mock()
        mock_create_async_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_async_sessionmaker.return_value = mock_session_factory
        
        pool = AsyncDatabaseConnectionPool(self.config)
        
        async with pool.get_session() as session:
            assert session == mock_session
        
        # بررسی آمار
        stats = pool.get_pool_status()
        assert "pool_size" in stats
        assert "checked_in" in stats
        assert "checked_out" in stats
    
    @patch('app.database_pool.create_async_engine')
    @patch('app.database_pool.async_sessionmaker')
    @pytest.mark.asyncio
    async def test_execute_async_query(self, mock_async_sessionmaker, mock_create_async_engine):
        """تست اجرای async query"""
        mock_engine = Mock()
        mock_create_async_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_session = AsyncMock()
        mock_result = Mock()
        mock_result.__aiter__ = AsyncMock(return_value=iter([{"id": 1, "name": "test"}]))
        mock_session.execute.return_value = mock_result
        mock_session_factory.return_value = mock_session
        mock_async_sessionmaker.return_value = mock_session_factory
        
        pool = AsyncDatabaseConnectionPool(self.config)
        
        result = await pool.execute_query("SELECT * FROM test", {"param": "value"})
        
        assert result == [{"id": 1, "name": "test"}]
        mock_session.execute.assert_called_once()
    
    @patch('app.database_pool.create_async_engine')
    @patch('app.database_pool.async_sessionmaker')
    @pytest.mark.asyncio
    async def test_execute_async_scalar(self, mock_async_sessionmaker, mock_create_async_engine):
        """تست اجرای async scalar query"""
        mock_engine = Mock()
        mock_create_async_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_session = AsyncMock()
        mock_result = Mock()
        mock_result.scalar.return_value = 42
        mock_session.execute.return_value = mock_result
        mock_session_factory.return_value = mock_session
        mock_async_sessionmaker.return_value = mock_session_factory
        
        pool = AsyncDatabaseConnectionPool(self.config)
        
        result = await pool.execute_scalar("SELECT COUNT(*) FROM test")
        
        assert result == 42
        mock_session.execute.assert_called_once()
    
    @patch('app.database_pool.create_async_engine')
    @patch('app.database_pool.async_sessionmaker')
    @pytest.mark.asyncio
    async def test_async_health_check_success(self, mock_async_sessionmaker, mock_create_async_engine):
        """تست async health check موفق"""
        mock_engine = Mock()
        mock_create_async_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_session = AsyncMock()
        mock_result = Mock()
        mock_result.scalar.return_value = 1
        mock_session.execute.return_value = mock_result
        mock_session_factory.return_value = mock_session
        mock_async_sessionmaker.return_value = mock_session_factory
        
        pool = AsyncDatabaseConnectionPool(self.config)
        
        result = await pool.health_check()
        
        assert result == True
    
    @patch('app.database_pool.create_async_engine')
    @patch('app.database_pool.async_sessionmaker')
    @pytest.mark.asyncio
    async def test_async_health_check_failure(self, mock_async_sessionmaker, mock_create_async_engine):
        """تست async health check ناموفق"""
        mock_engine = Mock()
        mock_create_async_engine.return_value = mock_engine
        mock_session_factory = Mock()
        mock_session = AsyncMock()
        mock_session.execute.side_effect = Exception("Connection failed")
        mock_session_factory.return_value = mock_session
        mock_async_sessionmaker.return_value = mock_session_factory
        
        pool = AsyncDatabaseConnectionPool(self.config)
        
        result = await pool.health_check()
        
        assert result == False
    
    @patch('app.database_pool.create_async_engine')
    @patch('app.database_pool.async_sessionmaker')
    @pytest.mark.asyncio
    async def test_async_close(self, mock_async_sessionmaker, mock_create_async_engine):
        """تست بستن async pool"""
        mock_engine = Mock()
        mock_create_async_engine.return_value = mock_engine
        mock_async_sessionmaker.return_value = Mock()
        
        pool = AsyncDatabaseConnectionPool(self.config)
        await pool.close()
        
        mock_engine.dispose.assert_called_once()

class TestDatabaseManager:
    """تست‌های Database Manager"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.config = DatabaseConfig(
            url="postgresql://test:test@localhost:5432/testdb",
            max_connections=5,
            min_connections=2
        )
    
    @patch('app.database_pool.DatabaseConnectionPool')
    @patch('app.database_pool.AsyncDatabaseConnectionPool')
    def test_initialize_pools(self, mock_async_pool, mock_sync_pool):
        """تست راه‌اندازی pool ها"""
        mock_sync_instance = Mock()
        mock_async_instance = Mock()
        mock_sync_pool.return_value = mock_sync_instance
        mock_async_pool.return_value = mock_async_instance
        
        manager = DatabaseManager(self.config)
        
        assert manager.sync_pool == mock_sync_instance
        assert manager.async_pool == mock_async_instance
    
    @patch('app.database_pool.DatabaseConnectionPool')
    @patch('app.database_pool.AsyncDatabaseConnectionPool')
    @pytest.mark.asyncio
    async def test_health_check(self, mock_async_pool, mock_sync_pool):
        """تست health check"""
        mock_sync_instance = Mock()
        mock_async_instance = Mock()
        mock_sync_instance.health_check.return_value = True
        mock_async_instance.health_check.return_value = True
        mock_sync_pool.return_value = mock_sync_instance
        mock_async_pool.return_value = mock_async_instance
        
        manager = DatabaseManager(self.config)
        
        result = await manager.health_check()
        
        assert result["sync_pool"] == True
        assert result["async_pool"] == True
    
    @patch('app.database_pool.DatabaseConnectionPool')
    @patch('app.database_pool.AsyncDatabaseConnectionPool')
    def test_get_stats(self, mock_async_pool, mock_sync_pool):
        """تست دریافت آمار"""
        mock_sync_instance = Mock()
        mock_async_instance = Mock()
        mock_sync_instance.get_pool_status.return_value = {"sync": "stats"}
        mock_async_instance.get_pool_status.return_value = {"async": "stats"}
        mock_sync_pool.return_value = mock_sync_instance
        mock_async_pool.return_value = mock_async_instance
        
        manager = DatabaseManager(self.config)
        
        stats = manager.get_stats()
        
        assert stats["sync_pool"] == {"sync": "stats"}
        assert stats["async_pool"] == {"async": "stats"}
    
    @patch('app.database_pool.DatabaseConnectionPool')
    @patch('app.database_pool.AsyncDatabaseConnectionPool')
    @pytest.mark.asyncio
    async def test_close(self, mock_async_pool, mock_sync_pool):
        """تست بستن manager"""
        mock_sync_instance = Mock()
        mock_async_instance = Mock()
        mock_sync_pool.return_value = mock_sync_instance
        mock_async_pool.return_value = mock_async_instance
        
        manager = DatabaseManager(self.config)
        await manager.close()
        
        mock_sync_instance.close.assert_called_once()
        mock_async_instance.close.assert_called_once()

if __name__ == "__main__":
    pytest.main([__file__])
