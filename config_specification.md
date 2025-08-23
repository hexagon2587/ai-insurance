# 知识闯关系统配置文件设计规范

## 概述

本文档定义了知识闯关系统配置文件的标准格式和规范，旨在提供统一、简洁、易于解析的配置方式。

## 文件格式

- 文件名：`info.txt`
- 编码：UTF-8
- 格式：键值对，使用等号（=）分隔
- 注释：以井号（#）开头的行

## 配置参数规范

### 基本原则

1. **参数名**：使用简洁的英文大写字母，单词间用下划线分隔
2. **参数值**：单行文本，不允许换行
3. **枚举值**：使用预定义的英文常量
4. **数值**：纯数字，不包含单位或其他文字

### 必需参数

| 参数名 | 类型 | 描述 | 示例 |
|--------|------|------|------|
| GRADE | String | 年级 | UNIVERSITY_FRESHMAN |
| SUBJECT | String | 专业/学科 | COMPUTER_SCIENCE |
| TOPIC | String | 评测主题 | PYTHON_BASICS |
| QUESTION_COUNT | Integer | 题目数量 | 10 |
| QUESTION_TYPE | Enum | 题目类型 | MULTIPLE_CHOICE |
| DIFFICULTY | Enum | 难度等级 | MEDIUM |
| KNOWLEDGE_BASE | String | 知识库内容 | Python is a programming language... |

### 枚举值定义

#### 年级 (GRADE)

- `PRIMARY_SCHOOL` - 小学
- `MIDDLE_SCHOOL` - 初中
- `HIGH_SCHOOL` - 高中
- `UNIVERSITY_FRESHMAN` - 大学一年级
- `UNIVERSITY_SOPHOMORE` - 大学二年级
- `UNIVERSITY_JUNIOR` - 大学三年级
- `UNIVERSITY_SENIOR` - 大学四年级
- `GRADUATE` - 研究生

#### 学科专业 (SUBJECT)

- `MATHEMATICS` - 数学
- `PHYSICS` - 物理
- `CHEMISTRY` - 化学
- `BIOLOGY` - 生物
- `COMPUTER_SCIENCE` - 计算机科学
- `ENGLISH` - 英语
- `CHINESE` - 语文
- `HISTORY` - 历史
- `GEOGRAPHY` - 地理
- `POLITICS` - 政治

#### 题目类型 (QUESTION_TYPE)

- `MULTIPLE_CHOICE` - 选择题
- `TRUE_FALSE` - 判断题
- `FILL_BLANK` - 填空题
- `SHORT_ANSWER` - 简答题
- `ESSAY` - 论述题

#### 难度等级 (DIFFICULTY)

- `EASY` - 简单
- `MEDIUM` - 中等
- `HARD` - 困难
- `EXPERT` - 专家级

## 配置文件示例

```
# 知识闯关系统配置文件
# 格式：参数名=参数值

GRADE=UNIVERSITY_FRESHMAN
SUBJECT=COMPUTER_SCIENCE
TOPIC=PYTHON_OPERATORS
QUESTION_COUNT=15
QUESTION_TYPE=MULTIPLE_CHOICE
DIFFICULTY=MEDIUM
KNOWLEDGE_BASE=Python operators include arithmetic operators (+, -, *, /, //, %, **), comparison operators (==, !=, <, >, <=, >=), logical operators (and, or, not), assignment operators (=, +=, -=, *=, /=), and bitwise operators (&, |, ^, ~, <<, >>). Operator precedence determines the order of operations in expressions.
```

## 验证规则

1. **必需参数检查**：所有必需参数必须存在
2. **枚举值验证**：枚举类型参数必须使用预定义的值
3. **数值范围**：QUESTION_COUNT 必须为正整数，范围 1-100
4. **字符长度**：KNOWLEDGE_BASE 内容长度不超过 5000 字符
5. **格式检查**：每行必须符合 `参数名=参数值` 格式

## 错误处理

- 缺少必需参数：抛出 `MissingRequiredParameterError`
- 无效枚举值：抛出 `InvalidEnumValueError`
- 数值超出范围：抛出 `ValueOutOfRangeError`
- 格式错误：抛出 `ConfigFormatError`

## 扩展性考虑

- 新增枚举值时，需要同时更新验证逻辑
- 新增参数时，需要更新必需参数列表
- 保持向后兼容性，旧配置文件应能正常解析

## 版本历史

- v1.0 - 初始版本，支持基本配置参数
- v2.0 - 规范化参数名，使用英文枚举值，禁止换行