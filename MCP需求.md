# MCP需求

## 项目概述
开发一个基于Python的MCP（Model Context Protocol）服务，提供MySQL数据库查询功能，允许AI助手通过MCP协议执行数据库操作。

## 功能需求

### 核心功能
- [x] MySQL数据库连接管理
- [x] SQL查询执行
- [x] 查询结果返回
- [x] 错误处理和日志记录

### MCP服务功能

#### Resources（资源服务）

##### 1. `database/tables`
- **功能**: 获取数据库中所有表名
- **类型**: 动态资源
- **返回**: 表名列表（JSON格式）

##### 2. `database/table/{table_name}/data`
- **功能**: 获取指定表的数据
- **类型**: 动态资源
- **URI参数**:
  - `table_name` - 表名
- **查询参数**:
  - `limit` (可选，默认1000) - 返回行数限制
  - `offset` (可选，默认0) - 偏移量
- **返回**: 表数据（JSON格式）

##### 3. `database/table/{table_name}/structure`
- **功能**: 获取指定表的结构信息
- **类型**: 动态资源
- **URI参数**:
  - `table_name` - 表名
- **返回**: 表结构信息（字段名、类型、约束等）

#### Prompts（提示词服务）

##### 1. `sql_query_assistant`
- **功能**: 根据用户的自然语言描述，生成SQL查询的提示词模板
- **参数**:
  - `query_description` (必需) - 用户的查询需求描述
  - `table_name` (可选) - 目标表名
- **返回**: 结构化的SQL查询提示词和建议

#### Tools（工具服务）

##### 1. `execute_complex_query`
- **功能**: 执行复杂的多表SQL查询
- **参数**:
  - `sql_query` (必需) - SQL查询语句（仅支持SELECT）
  - `limit` (可选，默认1000) - 结果行数限制
- **返回**: 查询结果（JSON格式）
- **安全限制**:
  - 仅允许SELECT查询语句
  - 禁止DDL/DML操作（CREATE、DROP、INSERT、UPDATE、DELETE等）
  - SQL语法验证和安全检查
  - 查询复杂度限制（如最多5个JOIN）

### 需求确认

#### 1. 数据库类型
- ✅ 使用MySQL数据库

#### 2. 查询功能范围
- ✅ 只支持SELECT查询（只读操作）
- ✅ 不支持INSERT、UPDATE、DELETE等写操作
- ✅ 不需要支持存储过程调用
- ✅ 不需要事务支持

#### 3. 安全性要求
- ✅ 数据库连接凭据通过.env配置文件管理
- ✅ 添加基本的SQL注入防护
- ✅ 允许访问数据库中的所有表

#### 4. 性能和限制
- ✅ 查询结果默认最多返回1000行
- ✅ 查询超时时间设置为30秒
- ✅ 支持分页查询（limit和offset参数）

#### 5. 配置管理
- ✅ 数据库连接信息通过.env文件配置
- ✅ 不需要支持多个数据库实例

## 技术栈
- **语言**: Python 3.8+
- **MCP框架**: 标准MCP协议实现（mcp包）
- **数据库驱动**: PyMySQL
- **开发工具**: mcp dev（用于启动开发服务器）
- **测试工具**: mcp inspector（用于功能测试和调试）

## 数据库配置
通过.env文件配置数据库连接信息：
```
MYSQL_HOST=localhost
MYSQL_PORT=3307
MYSQL_USER=root
MYSQL_PASSWORD=root
MYSQL_DATABASE=mcp
```

## 交付物
- [ ] MCP服务器代码
- [ ] 配置文件模板
- [ ] 使用说明文档
- [ ] 测试用例

## 实现方式
- **目标**: 学习和实践MCP协议
- **技术选择**: 使用标准MCP协议实现（支持mcp dev启动）
- **实现**: 单个Python文件，简单直接
- **测试**: 使用mcp dev启动服务，在mcp inspector中测试
- **启动方式**: 通过 `mcp dev` 命令启动服务
- **调试工具**: 使用mcp inspector进行功能测试和调试
- **部署**: 后续发布到服务器时使用SSE协议

## 项目状态
- 状态：✅ 开发完成，服务正常运行
- 创建时间：2025-01-08
- 完成时间：2025-01-08
- 最后更新：2025-01-08

---

## 实现完成情况

### 已完成功能 ✅
- [x] MySQL数据库连接管理
- [x] SQL查询执行
- [x] 查询结果返回
- [x] 错误处理和日志记录

### MCP服务功能实现状态

#### Resources（资源服务） ✅
- [x] `database://tables` - 获取数据库中所有表名
- [x] `database://table/{table_name}/data` - 获取指定表的数据（支持分页）
- [x] `database://table/{table_name}/structure` - 获取指定表的结构信息

#### Prompts（提示词服务） ✅
- [x] `sql_query_assistant` - SQL查询助手提示词

#### Tools（工具服务） ✅
- [x] `execute_complex_query` - 执行复杂的多表SQL查询

### 交付物完成状态 ✅
- [x] MCP服务器代码 (`mcp_server.py`)
- [x] 配置文件模板 (`.env`)
- [x] 依赖配置 (`requirements.txt`)
- [x] 使用说明文档 (`README.md`)

### 测试验证 ✅
- [x] 通过 `mcp dev` 启动服务
- [x] 在 MCP Inspector 中测试所有功能
- [x] 数据库连接正常
- [x] 所有Resources、Prompts、Tools服务正常响应

## 需求总结
✅ 所有需求已完成实现并测试通过，MCP服务正常运行。

### 核心要点：
- MySQL数据库连接（通过.env配置）
- **3个Resources服务**：数据库表列表、表数据、表结构
- **1个Prompts服务**：SQL查询助手提示词
- **1个Tools服务**：复杂多表查询执行
- 只读操作，支持分页，有安全防护
- 使用Python + 标准MCP协议开发

### MCP服务架构：
- **Resources**: 提供数据库信息的动态资源访问
- **Prompts**: 提供SQL查询辅助的提示词模板
- **Tools**: 执行复杂的多表查询操作
- **URI设计**: 使用RESTful风格的资源路径
- **安全机制**: SQL语法验证、查询复杂度限制、注入防护

### 开发和测试流程：
- **开发启动**: 使用 `mcp dev` 命令启动开发服务器
- **功能测试**: 在 mcp inspector 中测试Resources、Prompts、Tools
- **调试支持**: 通过inspector查看请求/响应和错误信息
- **标准协议**: 遵循MCP标准协议，确保兼容性