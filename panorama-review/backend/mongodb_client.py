"""
统一 MongoDB 客户端 - 全景复盘系统
支持所有6个板块的数据存储和查询
"""
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

from pymongo import MongoClient, DESCENDING, ASCENDING
from pymongo.errors import PyMongoError, DuplicateKeyError
from bson import ObjectId

from config import MONGODB_CONFIG

logger = logging.getLogger(__name__)


class MongoDBClient:
    """MongoDB 统一客户端"""

    def __init__(self):
        self.uri = MONGODB_CONFIG["uri"]
        self.database_name = MONGODB_CONFIG["database"]
        self.collections_config = MONGODB_CONFIG["collections"]
        self.client: Optional[MongoClient] = None
        self.db = None
        self._connect()

    def _connect(self) -> bool:
        """建立 MongoDB 连接"""
        try:
            self.client = MongoClient(
                self.uri,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000
            )
            self.client.admin.command('ping')
            self.db = self.client[self.database_name]
            self._create_indexes()
            logger.info(f"MongoDB 连接成功: {self.database_name}")
            return True
        except PyMongoError as e:
            logger.error(f"MongoDB 连接失败: {e}")
            return False

    def _create_indexes(self):
        """为所有集合创建索引"""
        indexes = {
            "market_indicators": [
                ([("timestamp", DESCENDING)], {"unique": True}),
                ([("datetime", DESCENDING)], {}),
            ],
            "stock_boards": [
                ([("stock_code", ASCENDING), ("date", DESCENDING)], {}),
                ([("board_height", DESCENDING)], {}),
                ([("sector_name", ASCENDING)], {}),
            ],
            "broken_boards": [
                ([("stock_code", ASCENDING), ("date", DESCENDING)], {}),
                ([("sector_name", ASCENDING)], {}),
            ],
            "sector_data": [
                ([("collection_id", ASCENDING)], {"unique": True}),
                ([("collection_timestamp", DESCENDING)], {}),
                ([("sectors.sector_name", ASCENDING)], {}),
            ],
            "dragon_tiger_records": [
                ([("stock_code", ASCENDING), ("date", DESCENDING)], {}),
                ([("seat_name", ASCENDING)], {}),
                ([("trade_date", DESCENDING)], {}),
            ],
            "custom_templates": [
                ([("user_id", ASCENDING), ("template_name", ASCENDING)], {"unique": True}),
                ([("created_at", DESCENDING)], {}),
            ],
            "trading_records": [
                ([("trade_date", DESCENDING)], {}),
                ([("stock_code", ASCENDING)], {}),
            ],
        }

        for coll_name, coll_indexes in indexes.items():
            collection = self.db[self.collections_config.get(coll_name, coll_name)]
            for keys, kwargs in coll_indexes:
                try:
                    collection.create_index(keys, **kwargs)
                except PyMongoError as e:
                    logger.warning(f"索引创建警告 ({coll_name}): {e}")

        logger.info("MongoDB 索引创建完成")

    def is_connected(self) -> bool:
        """检查连接状态"""
        if not self.client:
            return False
        try:
            self.client.admin.command('ping')
            return True
        except PyMongoError:
            return False

    def get_collection(self, name: str):
        """获取指定集合"""
        coll_name = self.collections_config.get(name, name)
        return self.db[coll_name]

    # ==================== 通用 CRUD ====================

    def insert_one(self, collection_name: str, document: dict) -> bool:
        """插入单条记录"""
        try:
            collection = self.get_collection(collection_name)
            document.setdefault("created_at", datetime.now())
            collection.insert_one(document)
            return True
        except DuplicateKeyError:
            logger.debug(f"记录已存在，跳过: {collection_name}")
            return False
        except PyMongoError as e:
            logger.error(f"插入失败 ({collection_name}): {e}")
            return False

    def insert_many(self, collection_name: str, documents: List[dict]) -> int:
        """批量插入"""
        if not documents:
            return 0
        try:
            collection = self.get_collection(collection_name)
            for doc in documents:
                doc.setdefault("created_at", datetime.now())
            result = collection.insert_many(documents, ordered=False)
            return len(result.inserted_ids)
        except PyMongoError as e:
            logger.error(f"批量插入失败 ({collection_name}): {e}")
            return 0

    def upsert_one(self, collection_name: str, query: dict, document: dict) -> bool:
        """更新或插入"""
        try:
            collection = self.get_collection(collection_name)
            document["updated_at"] = datetime.now()
            collection.update_one(query, {"$set": document}, upsert=True)
            return True
        except PyMongoError as e:
            logger.error(f"upsert 失败 ({collection_name}): {e}")
            return False

    def find(
        self,
        collection_name: str,
        query: dict = None,
        sort: List[tuple] = None,
        limit: int = 100,
        skip: int = 0,
        projection: dict = None
    ) -> List[dict]:
        """通用查询"""
        try:
            collection = self.get_collection(collection_name)
            cursor = collection.find(query or {}, projection)
            if sort:
                cursor = cursor.sort(sort)
            if skip:
                cursor = cursor.skip(skip)
            if limit:
                cursor = cursor.limit(limit)
            return list(cursor)
        except PyMongoError as e:
            logger.error(f"查询失败 ({collection_name}): {e}")
            return []

    def count(self, collection_name: str, query: dict = None) -> int:
        """计数"""
        try:
            collection = self.get_collection(collection_name)
            return collection.count_documents(query or {})
        except PyMongoError as e:
            logger.error(f"计数失败 ({collection_name}): {e}")
            return 0

    def aggregate(self, collection_name: str, pipeline: List[dict]) -> List[dict]:
        """聚合查询"""
        try:
            collection = self.get_collection(collection_name)
            return list(collection.aggregate(pipeline))
        except PyMongoError as e:
            logger.error(f"聚合失败 ({collection_name}): {e}")
            return []

    def delete_old(self, collection_name: str, days: int = 30) -> int:
        """删除旧数据"""
        try:
            collection = self.get_collection(collection_name)
            cutoff = datetime.now() - timedelta(days=days)
            result = collection.delete_many({"created_at": {"$lt": cutoff}})
            return result.deleted_count
        except PyMongoError as e:
            logger.error(f"删除旧数据失败 ({collection_name}): {e}")
            return 0

    def check_exists(self, collection_name: str, query: dict) -> bool:
        """检查记录是否存在"""
        return self.count(collection_name, query) > 0

    def close(self):
        """关闭连接"""
        if self.client:
            self.client.close()
            logger.info("MongoDB 连接已关闭")


# 全局单例
db_client = MongoDBClient()
