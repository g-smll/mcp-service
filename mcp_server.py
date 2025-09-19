import json
import logging
import os
import sys
from typing import Dict, List, Optional, Tuple

import pymysql
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

# 加载环境变量
load_dotenv()

# 配置日志 - 使用stderr避免干扰MCP的stdio通信
logging.basicConfig(
    level=logging.ERROR,  # 只记录错误日志，避免干扰MCP通信
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stderr)  # 使用stderr而不是stdout
    ]
)
logger = logging.getLogger(__name__)

# 创建FastMCP应用
mcp = FastMCP("MySQL Database Service")

# 数据库连接配置
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'database': os.getenv('MYSQL_DATABASE', 'mcp'),
    'charset': 'utf8mb4',
    'autocommit': True,
    'connect_timeout': 30,
    'read_timeout': 30,
    'write_timeout': 30
}


class DatabaseManager:
    """数据库连接管理器"""

    def __init__(self):
        self.connection = None
        self.max_retries = int(os.getenv('DB_MAX_RETRIES', 5))
        self.retry_delay = int(os.getenv('DB_RETRY_DELAY', 5))

    def connect(self):
        """建立数据库连接带重试机制"""
        for attempt in range(self.max_retries):
            try:
                self.connection = pymysql.connect(**DB_CONFIG)
                logger.info(f"Database connected successfully on attempt {attempt + 1}")
                return True
            except Exception as e:
                logger.error(f"Database connection attempt {attempt + 1} failed: {e}")
                if attempt < self.max_retries - 1:
                    logger.info(f"Retrying in {self.retry_delay} seconds...")
                    #time.sleep(self.retry_delay)
                else:
                    logger.error("All database connection attempts failed")
        return False

    def get_connection(self):
        """获取数据库连接"""
        if not self.connection or not self.connection.open:
            if not self.connect():
                raise Exception("无法建立数据库连接")
        return self.connection

    def execute_query(self, sql: str, params: Optional[Tuple] = None) -> List[Dict]:
        """执行查询并返回结果"""
        conn = self.get_connection()
        try:
            with conn.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(sql, params)
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"查询执行失败: {e}")
            raise


# 全局数据库管理器
db_manager = DatabaseManager()

# 注册信号处理器将在后续添加
# signal.signal(signal.SIGTERM, signal_handler)
# signal.signal(signal.SIGINT, signal_handler)


# Resources服务
@mcp.resource("database://tables")
async def get_database_tables() -> str:
    """获取数据库中所有表名"""
    try:
        sql = "SHOW TABLES"
        results = db_manager.execute_query(sql)

        # 提取表名
        table_key = f"Tables_in_{DB_CONFIG['database']}"
        tables = [row[table_key] for row in results]

        return json.dumps({
            "tables": tables,
            "count": len(tables),
            "database": DB_CONFIG['database']
        }, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.error(f"获取表列表失败: {e}")
        error_msg = str(e).encode('utf-8').decode('utf-8') if isinstance(str(e), str) else str(e)
        return json.dumps({"error": error_msg}, ensure_ascii=False, indent=2)


@mcp.resource("database://table/{table_name}/data")
async def get_table_data(table_name: str) -> str:
    """获取指定表的数据"""
    try:
        # 默认限制
        limit = 1000
        offset = 0

        # 构建SQL查询
        sql = f"SELECT * FROM `{table_name}` LIMIT %s OFFSET %s"
        results = db_manager.execute_query(sql, (limit, offset))

        # 获取总行数
        count_sql = f"SELECT COUNT(*) as total FROM `{table_name}`"
        count_result = db_manager.execute_query(count_sql)
        total_count = count_result[0]['total'] if count_result else 0

        return json.dumps({
            "table_name": table_name,
            "data": results,
            "pagination": {
                "limit": limit,
                "offset": offset,
                "returned": len(results),
                "total": total_count
            }
        }, ensure_ascii=False, indent=2, default=str)

    except Exception as e:
        logger.error(f"获取表数据失败: {e}")
        error_msg = str(e).encode('utf-8').decode('utf-8') if isinstance(str(e), str) else str(e)
        return json.dumps({"error": error_msg}, ensure_ascii=False, indent=2)


@mcp.resource("database://table/{table_name}/structure")
async def get_table_structure(table_name: str) -> str:
    """获取指定表的结构信息"""
    try:
        # 获取表结构
        sql = f"DESCRIBE `{table_name}`"
        results = db_manager.execute_query(sql)

        # 获取表的创建语句（可选）
        try:
            create_sql = f"SHOW CREATE TABLE `{table_name}`"
            create_result = db_manager.execute_query(create_sql)
            create_statement = create_result[0]['Create Table'] if create_result else None
        except:
            create_statement = None

        return json.dumps({
            "table_name": table_name,
            "columns": results,
            "create_statement": create_statement
        }, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.error(f"获取表结构失败: {e}")
        error_msg = str(e).encode('utf-8').decode('utf-8') if isinstance(str(e), str) else str(e)
        return json.dumps({"error": error_msg}, ensure_ascii=False, indent=2)


# Prompts服务
@mcp.prompt()
async def sql_query_assistant(query_description: str, table_name: str = "") -> str:
    """SQL查询助手提示词"""

    # 获取可用的表列表
    try:
        tables_result = await get_database_tables()
        tables_data = json.loads(tables_result)
        available_tables = tables_data.get("tables", [])
    except:
        available_tables = []

    # 如果指定了表名，获取表结构
    table_structure = ""
    if table_name:
        try:
            structure_result = await get_table_structure(table_name)
            structure_data = json.loads(structure_result)
            if "columns" in structure_data:
                table_structure = f"\n\n表 '{table_name}' 的结构:\n"
                for col in structure_data["columns"]:
                    table_structure += f"- {col['Field']}: {col['Type']} ({col['Null']}, {col['Key']})\n"
        except:
            pass

    prompt = f"""你是一个MySQL数据库查询助手。用户需要根据以下描述生成SQL查询：

用户需求: {query_description}

可用的数据库表: {', '.join(available_tables)}
{table_structure}

请帮助用户生成合适的SQL查询语句。注意：
1. 查询结果默认限制1000行
2. 使用适当的WHERE条件过滤数据
3. 考虑使用ORDER BY排序结果

请提供：
1. 推荐的SQL查询语句
2. 查询逻辑的简要说明
3. 如果需要，提供查询优化建议
"""

    return prompt


# Tools服务
@mcp.tool()
async def execute_complex_query(sql_query: str, limit: int = 1000) -> str:
    """执行复杂的多表SQL查询"""
    try:
        # 限制返回行数
        limit = min(limit, 1000)

        # 如果查询中没有LIMIT，添加LIMIT
        sql_upper = sql_query.upper()
        if 'LIMIT' not in sql_upper:
            sql_query = f"{sql_query.rstrip(';')} LIMIT {limit}"

        # 执行查询
        results = db_manager.execute_query(sql_query)

        return json.dumps({
            "sql": sql_query,
            "results": results,
            "count": len(results),
            "limit": limit,
            "success": True
        }, ensure_ascii=False, indent=2, default=str)

    except Exception as e:
        logger.error(f"复杂查询执行失败: {e}")
        error_msg = str(e).encode('utf-8').decode('utf-8') if isinstance(str(e), str) else str(e)
        return json.dumps({
            "error": error_msg,
            "sql": sql_query,
            "success": False
        }, ensure_ascii=False, indent=2)





def main():
    """主函数 - 支持stdio和sse两种模式"""
    import argparse

    # 从环境变量读取默认配置
    default_mode = os.getenv('MCP_MODE', 'stdio')
    default_host = os.getenv('MCP_HOST', '0.0.0.0')
    default_port = int(os.getenv('MCP_PORT', 8000))

    parser = argparse.ArgumentParser(description='MCP MySQL数据库服务')
    # 切换协模式 - 使用环境变量作为默认值
    parser.add_argument('--mode', choices=['stdio', 'sse'], default=default_mode,help=f'运行模式: stdio 或 sse (默认: {default_mode})')
    parser.add_argument('--host', default=default_host, help=f'服务器绑定地址 (默认: {default_host})')
    parser.add_argument('--port', type=int, default=default_port, help=f'服务器端口 (默认: {default_port})')

    args = parser.parse_args()

    # 打印mode的值
    print(f"当前模式: {args.mode}")
    if args.mode == 'sse':
        print(f"服务器地址: {args.host}:{args.port}")

    if args.mode == 'sse':
        # SSE模式 - 使用FastMCP的sse_app并直接控制Uvicorn
        import uvicorn
        
        # 获取FastMCP的Starlette应用
        app = mcp.sse_app()
        
        # 直接启动Uvicorn服务器，明确指定host和port
        uvicorn.run(app, host=args.host, port=args.port)
    else:
        # stdio模式 - 默认模式，用于mcp dev
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()