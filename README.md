# New Retail Core Modules Prototype

一个只聚焦图片内蓝色重点模块的原型：

- 新零售产品管理
- 新零售打包模型

当前阶段优先完成：

1. 定义模块之间的通信数据结构
2. 提供样本数据
3. 打通产品管理 -> 打包模型 -> View 展示数据 的最小链路

## 当前范围

### 重点模块

- **新零售产品管理**
  - 维护产品和价格信息
  - 提供标准产品数据给打包模型消费
- **新零售打包模型**
  - 接收产品候选、运价信息、OD 服务、外部依赖字典
  - 输出打包结果和 View 展示数据

### 暂不实现

- 图片中的灰色模块复杂逻辑
- 图片中的白色模块 AI 辅助构建能力
- 更完整的航空报价/下单流程

## 技术栈

- FastAPI
- 原生 HTML / CSS / JavaScript
- JSON 文件持久化
- pytest

## 快速启动

安装依赖：

```bash
python3 -m pip install --user -r requirements.txt
```

启动服务：

```bash
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

打开浏览器访问：

```text
http://127.0.0.1:8000
```

## 测试

```bash
python3 -m pytest
```

## API

- `GET /api/health` 健康检查
- `GET /api/contracts` 获取模块通信契约和样本 payload
- `GET /api/products` 获取产品管理模块中的产品列表
- `GET /api/products/{product_id}` 获取单个产品
- `POST /api/products` 创建产品
- `PUT /api/products/{product_id}` 更新产品
- `DELETE /api/products/{product_id}` 删除产品
- `POST /api/packaging/preview` 生成打包模型预览结果

## 关键通信结构

### 1. 产品管理 -> 打包模型

传递内容包含：

- 产品编码
- 产品名称
- 产品分类
- 销售价
- 支持渠道
- 标签
- 扩展属性

### 2. 打包模型 -> View 展示

传递内容包含：

- 打包编码
- 打包名称
- 原价 / 打包价 / 节省金额
- 组件清单
- 展示卡片标题、副标题、价格亮点

## 样本数据

项目内置了几类示例产品：

- 灵活经济舱
- 20KG 托运行李
- 前排座位
- 休息室权益
- 家庭套餐

并内置了两条重点通信契约：

- 新零售产品管理 -> 新零售打包模型
- 新零售打包模型 -> View 展示
