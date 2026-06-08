"""
板块6: 自定义模板服务 ⭐ 新建板块
"""
from datetime import datetime
from typing import Dict, List, Optional

from mongodb_client import db_client
from config import MONGODB_CONFIG

COLLECTION = MONGODB_CONFIG["collections"]["custom_templates"]
DEFAULT_USER = "default"


class TemplateService:

    def save_template(self, template: Dict) -> bool:
        """保存自定义复盘模板"""
        template.setdefault("user_id", DEFAULT_USER)
        template.setdefault("created_at", datetime.now())
        template["updated_at"] = datetime.now()

        query = {
            "user_id": template["user_id"],
            "template_name": template["template_name"],
        }
        return db_client.upsert_one(COLLECTION, query, template)

    def get_templates(self, user_id: str = DEFAULT_USER) -> List[Dict]:
        """获取用户所有模板"""
        return db_client.find(
            COLLECTION,
            query={"user_id": user_id},
            sort=[("updated_at", -1)],
            limit=50
        )

    def get_template(self, template_name: str, user_id: str = DEFAULT_USER) -> Optional[Dict]:
        """获取指定模板"""
        results = db_client.find(
            COLLECTION,
            query={"user_id": user_id, "template_name": template_name},
            limit=1
        )
        return results[0] if results else None

    def delete_template(self, template_name: str, user_id: str = DEFAULT_USER) -> bool:
        """删除模板"""
        db_client.get_collection(COLLECTION).delete_one({
            "user_id": user_id,
            "template_name": template_name,
        })
        return True

    def apply_template(self, template_name: str, user_id: str = DEFAULT_USER) -> Optional[Dict]:
        """
        一键加载模板
        返回该模板配置的筛选条件和模块，供前端渲染
        """
        template = self.get_template(template_name, user_id)
        if not template:
            return None

        return {
            "template_name": template["template_name"],
            "filters": {
                "board_height": template.get("filter_board_height", []),
                "market_type": template.get("filter_market_type", []),
                "sectors": template.get("filter_sectors", []),
                "board_type": template.get("filter_board_type", []),
                "seal_time_range": template.get("filter_seal_time_range", []),
                "market_cap_range": template.get("filter_market_cap_range", ""),
                "exclude_st": template.get("exclude_st", True),
            },
            "enabled_modules": template.get("enabled_modules", []),
            "sort": {
                "field": template.get("sort_field", "board_height"),
                "order": template.get("sort_order", "desc"),
            }
        }

    def get_filter_options(self) -> Dict:
        """获取所有可用的筛选选项"""
        from config import CUSTOM_TEMPLATE_CONFIG
        return CUSTOM_TEMPLATE_CONFIG["filter_options"]

    def get_default_template(self) -> Dict:
        """获取默认模板 (首次使用)"""
        return {
            "template_name": "默认模板",
            "filters": {
                "board_height": [],
                "market_type": [],
                "sectors": [],
                "board_type": [],
                "seal_time_range": [],
                "market_cap_range": "",
                "exclude_st": True,
            },
            "enabled_modules": [
                "market_mood",
                "board_hierarchy",
                "broken_board",
                "sector_rotation",
                "dragon_tiger",
            ],
            "sort": {"field": "board_height", "order": "desc"},
        }
