"""
分页工具函数
从请求参数中提取分页信息，返回 skip/limit 供 Repository 使用
"""


def get_pagination(page: int = 1, page_size: int = 20) -> tuple[int, int]:
    """
    计算 skip 和 limit
    :param page: 页码（从 1 开始）
    :param page_size: 每页条数（1-100）
    :return: (skip, limit) 元组
    """
    page = max(1, page)
    page_size = max(1, min(100, page_size))  # 限制 1-100
    skip = (page - 1) * page_size
    return skip, page_size
