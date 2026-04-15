
# Codeforces 随机抽题工具

本工具用于根据多个 Codeforces 用户的做题记录，从他们都没有 AC 过的题目中随机抽取训练题。

## 文件结构

```text
.
├── main.py
├── handles.txt
└── README.md
````

## 安装依赖

```bash
pip install requests
```

## 准备用户列表

新建 `handles.txt`，每一行写一个 Codeforces 用户 ID：

```text
user1
user2
user3
```

空行会被自动忽略。

## 修改抽题计划

在 `main.py` 中修改 `plan`：

```python
plan = [
    {
        "rating_min": 800,
        "rating_max": 900,
        "tags": ["binary search"],
        "tag_mode": "all",
        "count": 2
    },
    {
        "rating_min": 1200,
        "rating_max": 1200,
        "tags": None,
        "tag_mode": "all",
        "count": 1
    }
]
```

字段说明：

| 字段           | 含义                                |
| ------------ | --------------------------------- |
| `rating_min` | 最低题目难度                            |
| `rating_max` | 最高题目难度                            |
| `tags`       | 需要包含的标签；不限制则写 `None`              |
| `tag_mode`   | `all` 表示必须包含全部标签，`any` 表示包含任意一个标签 |
| `count`      | 抽取题目数量                            |

## 示例

### 抽 2 道 800-900 分二分题

```python
{
    "rating_min": 800,
    "rating_max": 900,
    "tags": ["binary search"],
    "tag_mode": "all",
    "count": 2
}
```

### 抽 1 道同时包含二分和 dp 的题

```python
{
    "rating_min": 800,
    "rating_max": 1200,
    "tags": ["binary search", "dp"],
    "tag_mode": "all",
    "count": 1
}
```

### 抽 3 道包含 greedy 或 math 的题

```python
{
    "rating_min": 1200,
    "rating_max": 1400,
    "tags": ["greedy", "math"],
    "tag_mode": "any",
    "count": 3
}
```

## 运行程序

```bash
python main.py
```

程序会输出每个用户的 AC 题数，并给出最终抽题结果：

```text
正在查询 user1 的 AC 题...
user1: AC 120 道

所有用户合计 AC 过 300 道不同题

抽题结果：
1. 800 | 1234A | Example Problem | tags=['binary search'] | https://codeforces.com/problemset/problem/1234/A
```

## 抽题规则

程序会：

1. 读取 `handles.txt` 中的所有用户；
2. 查询每个用户的 Codeforces AC 记录；
3. 合并所有用户 AC 过的题目；
4. 从 Codeforces 全题库中排除这些题；
5. 按 `plan` 中设置的 rating、tag 和数量随机抽题。

也就是说，最终抽出的题目满足：

```text
所有用户都没有 AC 过
```

## 常见 Codeforces Tags

```text
binary search
dp
greedy
math
implementation
brute force
constructive algorithms
data structures
dfs and similar
graphs
number theory
sortings
strings
two pointers
trees
```

## 注意事项

* Codeforces tag 必须使用英文原始名称，例如“二分”应写作 `binary search`。
* 如果候选题不足，程序会报错并提示是哪一组条件不足。
* 多个抽题条件之间不会重复抽到同一道题。
* 查询用户提交记录较多时，运行时间会变长。
