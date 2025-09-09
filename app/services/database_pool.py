"""
مدیریت Connection Pool برای دیتابیس
"""
import asyncio
import logging
from typing import Optional, Dict, Any, List
from contextlib import asynccontextmanager
from sqlalchemy import create_engine, text
from sqlalchemy.pool import QueuePool, StaticPool
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
import time
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class DatabaseConfig:
    """تنظیمات دیتابیس"""
    url: str
    max_connections: int = 20
    min_connections: int = 5
    pool_timeout: int = 30
    pool_recycle: int = 3600
    pool_pre_ping: bool = True
    echo: bool = False

class DatabaseConnectionPool:
    """مدیریت Connection Pool برای دیتابیس"""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.engine = None
        self.session_factory = None
        self._lock = asyncio.Lock()
        self._stats = {
            "total_connections": 0,
            "active_connections": 0,
            "idle_connections": 0,
            "failed_connections": 0,
            "connection_attempts": 0
        }
        self._initialize_engine()
    
    def _initialize_engine(self):
        """راه‌اندازی engine دیتابیس"""
        try:
            # ایجاد engine با connection pooling
            self.engine = create_engine(
                self.config.url,
                poolclass=QueuePool,
                pool_size=self.config.min_connections,
                max_overflow=self.config.max_connections - self.config.min_connections,
                pool_timeout=self.config.pool_timeout,
                pool_recycle=self.config.pool_recycle,
                pool_pre_ping=self.config.pool_pre_ping,
                echo=self.config.echo
            )
            
            # ایجاد session factory
            self.session_factory = sessionmaker(
                bind=self.engine,
                expire_on_commit=False
            )
            
            logger.info("Engine دیتابیس با موفقیت راه‌اندازی شد")
            
        except Exception as e:
            logger.error(f"خطا در راه‌اندازی engine دیتابیس: {e}")
            raise
    
    @asynccontextmanager
    async def get_session(self):
        """دریافت session از pool"""
        session = None
        start_time = time.time()
        
        try:
            async with self._lock:
                self._stats["connection_attempts"] += 1
            
            # ایجاد session
            session = self.session_factory()
            self._stats["active_connections"] += 1
            
            logger.debug(f"Session دریافت شد در {time.time() - start_time:.3f} ثانیه")
            
            yield session
            
        except Exception as e:
            logger.error(f"خطا در session دیتابیس: {e}")
            self._stats["failed_connections"] += 1
            if session:
                session.rollback()
            raise
        
        finally:
            if session:
                try:
                    session.close()
                    self._stats["active_connections"] -= 1
                    self._stats["idle_connections"] += 1
                except Exception as e:
                    logger.error(f"خطا در بستن session: {e}")
    
    async def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """اجرای query با session"""
        async with self.get_session() as session:
            try:
                result = session.execute(text(query), params or {})
                return [dict(row) for row in result]
            except Exception as e:
                logger.error(f"خطا در اجرای query: {e}")
                raise
    
    async def execute_scalar(self, query: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """اجرای scalar query"""
        async with self.get_session() as session:
            try:
                result = session.execute(text(query), params or {})
                return result.scalar()
            except Exception as e:
                logger.error(f"خطا در اجرای scalar query: {e}")
                raise
    
    def get_pool_status(self) -> Dict[str, Any]:
        """دریافت وضعیت pool"""
        if self.engine:
            pool = self.engine.pool
            return {
                "pool_size": pool.size(),
                "checked_in": pool.checkedin(),
                "checked_out": pool.checkedout(),
                "overflow": pool.overflow(),
                "invalid": pool.invalid(),
                "stats": self._stats.copy()
            }
        return {"error": "Engine راه‌اندازی نشده"}
    
    async def health_check(self) -> bool:
        """بررسی سلامت دیتابیس"""
        try:
            async with self.get_session() as session:
                result = session.execute(text("SELECT 1"))
                return result.scalar() == 1
        except Exception as e:
            logger.error(f"خطا در health check: {e}")
            return False
    
    def close(self):
        """بستن pool"""
        if self.engine:
            self.engine.dispose()
            logger.info("Connection pool بسته شد")

class AsyncDatabaseConnectionPool:
    """مدیریت Async Connection Pool"""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.engine = None
        self.session_factory = None
        self._lock = asyncio.Lock()
        self._stats = {
            "total_connections": 0,
            "active_connections": 0,
            "idle_connections": 0,
            "failed_connections": 0,
            "connection_attempts": 0
        }
        self._initialize_async_engine()
    
    def _initialize_async_engine(self):
        """راه‌اندازی async engine"""
        try:
            # تبدیل URL به async
            async_url = self.config.url.replace("postgresql://", "postgresql+asyncpg://")
            
            self.engine = create_async_engine(
                async_url,
                pool_size=self.config.min_connections,
                max_overflow=self.config.max_connections - self.config.min_connections,
                pool_timeout=self.config.pool_timeout,
                pool_recycle=self.config.pool_recycle,
                pool_pre_ping=self.config.pool_pre_ping,
                echo=self.config.echo
            )
            
            self.session_factory = async_sessionmaker(
                bind=self.engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            logger.info("Async engine دیتابیس با موفقیت راه‌اندازی شد")
            
        except Exception as e:
            logger.error(f"خطا در راه‌اندازی async engine: {e}")
            raise
    
    @asynccontextmanager
    async def get_session(self):
        """دریافت async session"""
        session = None
        start_time = time.time()
        
        try:
            async with self._lock:
                self._stats["connection_attempts"] += 1
            
            session = self.session_factory()
            self._stats["active_connections"] += 1
            
            logger.debug(f"Async session دریافت شد در {time.time() - start_time:.3f} ثانیه")
            
            yield session
            
        except Exception as e:
            logger.error(f"خطا در async session: {e}")
            self._stats["failed_connections"] += 1
            if session:
                await session.rollback()
            raise
        
        finally:
            if session:
                try:
                    await session.close()
                    self._stats["active_connections"] -= 1
                    self._stats["idle_connections"] += 1
                except Exception as e:
                    logger.error(f"خطا در بستن async session: {e}")
    
    async def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """اجرای async query"""
        async with self.get_session() as session:
            try:
                result = await session.execute(text(query), params or {})
                return [dict(row) for row in result]
            except Exception as e:
                logger.error(f"خطا در اجرای async query: {e}")
                raise
    
    async def execute_scalar(self, query: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """اجرای async scalar query"""
        async with self.get_session() as session:
            try:
                result = await session.execute(text(query), params or {})
                return result.scalar()
            except Exception as e:
                logger.error(f"خطا در اجرای async scalar query: {e}")
                raise
    
    def get_pool_status(self) -> Dict[str, Any]:
        """دریافت وضعیت async pool"""
        if self.engine:
            pool = self.engine.pool
            return {
                "pool_size": pool.size(),
                "checked_in": pool.checkedin(),
                "checked_out": pool.checkedout(),
                "overflow": pool.overflow(),
                "invalid": pool.invalid(),
                "stats": self._stats.copy()
            }
        return {"error": "Async engine راه‌اندازی نشده"}
    
    async def health_check(self) -> bool:
        """بررسی سلامت async دیتابیس"""
        try:
            async with self.get_session() as session:
                result = await session.execute(text("SELECT 1"))
                return result.scalar() == 1
        except Exception as e:
            logger.error(f"خطا در async health check: {e}")
            return False
    
    async def close(self):
        """بستن async pool"""
        if self.engine:
            await self.engine.dispose()
            logger.info("Async connection pool بسته شد")

class DatabaseManager:
    """مدیریت کلی دیتابیس"""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.sync_pool = None
        self.async_pool = None
        self._initialize_pools()
    
    def _initialize_pools(self):
        """راه‌اندازی pool ها"""
        try:
            self.sync_pool = DatabaseConnectionPool(self.config)
            self.async_pool = AsyncDatabaseConnectionPool(self.config)
            logger.info("Database pools راه‌اندازی شدند")
        except Exception as e:
            logger.error(f"خطا در راه‌اندازی database pools: {e}")
            raise
    
    async def get_sync_session(self):
        """دریافت sync session"""
        return self.sync_pool.get_session()
    
    async def get_async_session(self):
        """دریافت async session"""
        return self.async_pool.get_session()
    
    async def health_check(self) -> Dict[str, bool]:
        """بررسی سلامت هر دو pool"""
        return {
            "sync_pool": await self.sync_pool.health_check(),
            "async_pool": await self.async_pool.health_check()
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """دریافت آمار pool ها"""
        return {
            "sync_pool": self.sync_pool.get_pool_status(),
            "async_pool": self.async_pool.get_pool_status()
        }
    
    async def close(self):
        """بستن تمام pool ها"""
        if self.sync_pool:
            self.sync_pool.close()
        if self.async_pool:
            await self.async_pool.close()
        logger.info("تمام database pools بسته شدند")

# Global database manager
database_config = DatabaseConfig(
    url="postgresql+psycopg2://postgres:postgres@localhost:5432/fastapi_db",
    max_connections=20,
    min_connections=5
)

database_manager = DatabaseManager(database_config)
