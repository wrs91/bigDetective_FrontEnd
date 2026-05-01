# Airline Offer Rule Engine

一个面向航空公司从传统收益管理向新零售模式转型的 Offer 规则引擎 MVP。

## 功能

- 航空 Offer 规则 CRUD
- 按优先级执行的规则匹配引擎
- 面向航空场景的条件字段
  - 销售渠道
  - 航线出发地/目的地
  - 舱位与票价产品
  - 会员等级
  - 提前预订天数
  - 旅客类型
  - 行程标签
- Offer 模拟器
- 静态前端管理页面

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
- `GET /api/meta` 获取支持的字段、操作符和示例输入
- `GET /api/rules` 获取规则列表
- `GET /api/rules/{rule_id}` 获取单条规则
- `POST /api/rules` 创建规则
- `PUT /api/rules/{rule_id}` 更新规则
- `DELETE /api/rules/{rule_id}` 删除规则
- `POST /api/evaluate` 运行 Offer 规则评估

## 默认规则示例

项目内置了几条航空新零售场景规则，例如：

- 国际长航线高价值旅客灵活票推荐
- 企业差旅座位与行李捆绑推荐
- 家庭出行附加服务折扣
- 临近起飞升舱 Offer
