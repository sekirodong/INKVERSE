# AstrBot 监控和日志指南

## 概述

本文档介绍AstrBot应用的监控和日志系统，包括如何配置、使用和分析监控数据。

---

## 日志系统

### 日志配置

日志配置通过环境变量控制，主要配置项包括：

```bash
# 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL=INFO

# 日志文件路径
LOG_FILE=logs/astrbot.log

# 日志文件最大大小（MB）
LOG_MAX_SIZE=10

# 日志文件备份数量
LOG_BACKUP_COUNT=5

# 是否输出到控制台
LOG_TO_CONSOLE=True
```

### 日志文件结构

应用会生成以下日志文件：

```
logs/
├── astrbot.log              # 主日志文件
├── astrbot_error.log        # 错误日志（ERROR及以上级别）
└── frontend_integration.log # 前端集成功能专用日志
```

### 日志格式

#### 文件日志格式
```
[2026-01-21 10:30:45] INFO in metaphysics: User 123 drew fortune: super_luck (coins: 25)
```

#### 控制台日志格式（带颜色）
```
[10:30:45] INFO: User 123 drew fortune: super_luck (coins: 25)
```

### 日志级别说明

| 级别 | 用途 | 示例 |
|------|------|------|
| DEBUG | 详细的调试信息 | 函数参数、中间变量值 |
| INFO | 一般信息 | API请求、业务操作 |
| WARNING | 警告信息 | 慢查询、可疑活动 |
| ERROR | 错误信息 | 异常、失败的操作 |
| CRITICAL | 严重错误 | 系统崩溃、数据损坏 |

### 业务日志

#### 抽签日志
```python
from app.utils.logging_config import BusinessLogger

BusinessLogger.log_fortune_draw(
    user_id=123,
    fortune_key='super_luck',
    coins=25
)
```

输出：
```
[2026-01-21 10:30:45] INFO [app.business.fortune] User 123 drew fortune: super_luck (coins: 25)
```

#### 墨币交易日志
```python
BusinessLogger.log_ink_coin_transaction(
    user_id=123,
    amount=25,
    transaction_type='earn',
    reason='每日抽签奖励'
)
```

输出：
```
[2026-01-21 10:30:45] INFO [app.business.ink_coin] User 123 earn 25 coins: 每日抽签奖励
```

#### MBTI测试日志
```python
BusinessLogger.log_mbti_test(
    user_id=123,
    personality_type='INTJ'
)
```

输出：
```
[2026-01-21 10:30:45] INFO [app.business.mbti] User 123 completed MBTI test: INTJ
```

### 安全日志

#### 认证日志
```python
from app.utils.logging_config import SecurityLogger

SecurityLogger.log_auth_attempt(
    username='user123',
    success=True,
    ip_address='192.168.1.100'
)
```

#### 可疑活动日志
```python
SecurityLogger.log_suspicious_activity(
    user_id=123,
    activity='multiple_failed_logins',
    details={'attempts': 5, 'time_window': '5min'}
)
```

---

## 性能监控

### 监控指标

应用自动收集以下性能指标：

#### 1. API调用指标
- 调用次数
- 平均响应时间
- 最小/最大响应时间
- 状态码分布

#### 2. 数据库查询指标
- 查询次数
- 平均查询时间
- 查询类型分布

#### 3. 缓存指标
- 缓存命中次数
- 缓存未命中次数
- 缓存命中率

#### 4. 错误指标
- 错误类型
- 错误消息
- 发生时间
- 相关端点

### 使用性能监控

#### 装饰器方式

```python
from app.utils.monitoring import track_performance, track_api_call

@track_performance
def complex_calculation():
    # 自动记录执行时间
    pass

@track_api_call
def api_endpoint():
    # 自动记录API性能指标
    pass
```

#### 手动记录

```python
from app.utils.monitoring import monitor

# 记录API调用
monitor.record_api_call(
    endpoint='/api/metaphysics/omikuji-draw',
    duration=0.234,
    status_code=200
)

# 记录缓存命中
monitor.record_cache_hit()

# 记录错误
monitor.record_error(
    error_type='ValueError',
    error_message='Invalid parameter',
    endpoint='/api/metaphysics/mbti/submit'
)
```

### 查看监控指标

#### API端点
```bash
GET /api/metrics
```

需要管理员权限。

#### 响应示例
```json
{
  "ok": true,
  "data": {
    "performance": {
      "api_calls": {
        "/api/metaphysics/omikuji-draw": {
          "count": 150,
          "avg_duration": 0.234,
          "min_duration": 0.120,
          "max_duration": 0.890,
          "status_codes": {
            "200": 145,
            "400": 5
          }
        }
      },
      "cache": {
        "hits": 1200,
        "misses": 300,
        "hit_rate": "80.00%"
      },
      "errors": [
        {
          "type": "ValueError",
          "message": "Invalid parameter",
          "endpoint": "/api/metaphysics/mbti/submit",
          "timestamp": "2026-01-21T10:30:45Z"
        }
      ]
    },
    "business": {
      "ink_coins": {
        "total_accounts": 1000,
        "total_balance": 50000,
        "total_earned": 100000,
        "total_spent": 50000,
        "total_transactions": 5000
      },
      "fortune": {
        "total_records": 3000,
        "today_draws": 150,
        "fortune_distribution": {
          "super_luck": 300,
          "good_luck": 750,
          "small_luck": 1050,
          "calm_luck": 600,
          "bad_luck": 300
        }
      },
      "mbti": {
        "total_results": 500,
        "personality_distribution": {
          "INTJ": 50,
          "ENFP": 45,
          "ISTJ": 40
        }
      }
    },
    "timestamp": "2026-01-21T10:30:45Z"
  }
}
```

---

## 关键指标监控

### 1. 墨币系统指标

**监控项**：
- 墨币账户总数
- 墨币总余额
- 累计获得/消费墨币
- 交易总数

**告警阈值**：
- 单用户墨币余额异常增长（>1000/天）
- 交易失败率 >5%

### 2. 抽签系统指标

**监控项**：
- 每日抽签总数
- 运势分布是否符合预期概率
- 抽签失败率

**告警阈值**：
- 每日抽签数异常下降（<平均值的50%）
- 运势分布偏差 >10%
- 抽签失败率 >1%

### 3. MBTI系统指标

**监控项**：
- 测试完成数
- 性格类型分布
- 测试中断率

**告警阈值**：
- 测试完成率 <80%
- 单一性格类型占比 >30%

### 4. API性能指标

**监控项**：
- API响应时间
- API错误率
- 并发请求数

**告警阈值**：
- 平均响应时间 >500ms
- P95响应时间 >1s
- 错误率 >1%

---

## 日志分析

### 使用grep分析日志

#### 查找错误
```bash
grep "ERROR" logs/astrbot.log
```

#### 查找特定用户的操作
```bash
grep "User 123" logs/frontend_integration.log
```

#### 查找慢查询
```bash
grep "Slow API call" logs/astrbot.log
```

#### 统计API调用次数
```bash
grep "API Request" logs/astrbot.log | wc -l
```

### 使用Python脚本分析

```python
import re
from collections import Counter

def analyze_api_calls(log_file):
    """分析API调用统计"""
    endpoints = []
    
    with open(log_file, 'r') as f:
        for line in f:
            match = re.search(r'API Request: \w+ (/api/\S+)', line)
            if match:
                endpoints.append(match.group(1))
    
    # 统计每个端点的调用次数
    counter = Counter(endpoints)
    
    print("Top 10 API endpoints:")
    for endpoint, count in counter.most_common(10):
        print(f"  {endpoint}: {count}")

analyze_api_calls('logs/astrbot.log')
```

---

## 告警配置

### 邮件告警

在`.env`中配置邮件服务器后，可以设置告警：

```python
from app.utils.logging_config import get_logger
import logging.handlers

logger = get_logger('app.alerts')

# 添加SMTP处理器
smtp_handler = logging.handlers.SMTPHandler(
    mailhost=('smtp.gmail.com', 587),
    fromaddr='alerts@astrbot.com',
    toaddrs=['admin@astrbot.com'],
    subject='AstrBot Alert',
    credentials=('username', 'password'),
    secure=()
)
smtp_handler.setLevel(logging.ERROR)
logger.addHandler(smtp_handler)
```

### 第三方监控服务

#### Sentry集成

```python
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

sentry_sdk.init(
    dsn="YOUR_SENTRY_DSN",
    integrations=[FlaskIntegration()],
    traces_sample_rate=1.0
)
```

---

## 日志轮转

日志文件会自动轮转，配置如下：

- **最大文件大小**：10MB（可配置）
- **备份文件数**：5个（可配置）
- **命名格式**：`astrbot.log.1`, `astrbot.log.2`, ...

### 手动清理旧日志

```bash
# 删除7天前的日志
find logs/ -name "*.log.*" -mtime +7 -delete
```

---

## 最佳实践

### 1. 日志级别选择

- **开发环境**：使用DEBUG级别，查看详细信息
- **测试环境**：使用INFO级别，记录关键操作
- **生产环境**：使用WARNING级别，只记录警告和错误

### 2. 敏感信息保护

**不要记录**：
- 用户密码
- JWT令牌
- 信用卡信息
- 个人隐私数据

**可以记录**：
- 用户ID
- 操作类型
- 时间戳
- 请求路径

### 3. 性能考虑

- 避免在循环中记录日志
- 使用异步日志处理器（生产环境）
- 定期清理旧日志文件
- 使用日志采样（高流量场景）

### 4. 日志结构化

使用结构化日志格式（JSON），便于机器解析：

```python
import json
import logging

logger = logging.getLogger(__name__)

log_data = {
    'event': 'fortune_draw',
    'user_id': 123,
    'fortune_key': 'super_luck',
    'coins': 25,
    'timestamp': '2026-01-21T10:30:45Z'
}

logger.info(json.dumps(log_data))
```

---

## 故障排查

### 常见问题

#### 1. 日志文件过大
**解决方案**：
- 降低日志级别
- 减小LOG_MAX_SIZE
- 增加LOG_BACKUP_COUNT
- 定期清理旧日志

#### 2. 日志写入失败
**可能原因**：
- 磁盘空间不足
- 权限问题
- 文件被锁定

**解决方案**：
```bash
# 检查磁盘空间
df -h

# 检查日志目录权限
ls -la logs/

# 检查文件是否被锁定
lsof logs/astrbot.log
```

#### 3. 性能下降
**可能原因**：
- 日志级别过低（DEBUG）
- 同步写入日志
- 日志文件过大

**解决方案**：
- 提高日志级别到INFO或WARNING
- 使用异步日志处理器
- 启用日志轮转

---

## 监控仪表板

### 推荐工具

1. **Grafana + Prometheus**
   - 实时监控
   - 可视化仪表板
   - 告警规则

2. **ELK Stack (Elasticsearch + Logstash + Kibana)**
   - 日志聚合
   - 全文搜索
   - 可视化分析

3. **Datadog**
   - APM监控
   - 日志管理
   - 告警通知

### 自定义仪表板

可以使用`/api/metrics`端点的数据构建自定义仪表板：

```javascript
// 前端示例
async function fetchMetrics() {
  const response = await fetch('/api/metrics');
  const data = await response.json();
  
  // 更新图表
  updateCharts(data.data);
}

setInterval(fetchMetrics, 60000); // 每分钟更新
```

---

## 总结

良好的监控和日志系统是保障应用稳定运行的关键。通过合理配置和使用本文档介绍的工具，您可以：

- 快速定位和解决问题
- 了解应用性能状况
- 发现潜在的安全威胁
- 优化用户体验

如有问题，请参考[故障排查](#故障排查)章节或联系技术支持。
