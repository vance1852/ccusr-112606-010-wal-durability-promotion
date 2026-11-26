# 分级提交凭据与数据库日志接管

合成清册列出启动前的关系及设备事实。两份事件使用同一清册，分别从头开始。出现于记录中的请求不保证已经受理，结果记录可能比申请更晚到达。

## 资料约定

`examples/inventory.json` 是清册。事件文件每行一个 JSON 对象，`at` 为到达记录端的演练时钟，同一时刻按文件顺序。业务发生顺序另由实际的事务位置、版本或设备观察给出。字段解释如下。

节点带输出故障域。正式提交除了主库日志还需要 independent_followers 数量的不同故障域耐久确认。节点观察使用 current epoch、parent history 和日志位置。普通 local 凭据承诺原主当时已本地耐久。fence 来自本地模拟控制面，confirm=done 才证明旧主已失去写权。candidate 只能据同一历史上已知耐久的日志推进接管。

examples/shift.jsonl 是值班记录，examples/comparison.jsonl 是独立对照。

## 本地运行

在项目根目录使用 Python 3.11 和标准库中的 SQLite。

```sh
python3 sources.py examples
python3 -m unittest discover -s tests -v
```

浏览程序将原样资料导入内存库，显示各来源记录数和 SQLite 完整性结果。使用 `--database` 可选定一个新文件持有同样的原始资料。
