"""
API: 板块6 - 自定义复盘模板 ⭐ 新建板块
"""
from fastapi import APIRouter, Body, Query

from services.template_service import TemplateService

router = APIRouter(prefix="/api/template", tags=["自定义模板"])
service = TemplateService()


@router.get("/options")
async def get_filter_options():
    """获取所有可用的筛选选项"""
    data = service.get_filter_options()
    return {"code": 0, "data": data}


@router.get("/default")
async def get_default():
    """获取默认模板"""
    data = service.get_default_template()
    return {"code": 0, "data": data}


@router.get("/list")
async def get_templates():
    """获取用户所有模板"""
    data = service.get_templates()
    return {"code": 0, "data": data}


@router.get("/{template_name}")
async def get_template(template_name: str):
    """获取指定模板"""
    data = service.get_template(template_name)
    return {"code": 0, "data": data}


@router.post("/save")
async def save_template(template: dict = Body(...)):
    """保存模板"""
    success = service.save_template(template)
    return {"code": 0, "success": success}


@router.delete("/{template_name}")
async def delete_template(template_name: str):
    """删除模板"""
    service.delete_template(template_name)
    return {"code": 0, "message": "删除成功"}


@router.post("/apply/{template_name}")
async def apply_template(template_name: str):
    """一键加载模板 (返回筛选条件和模块配置)"""
    data = service.apply_template(template_name)
    if data:
        return {"code": 0, "data": data}
    return {"code": 1, "message": "模板不存在"}
