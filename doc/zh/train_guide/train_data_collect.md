# Copilot训练数据收集指导

## 调优程序执行

配置好copilot使用通用大模型，执行调优程序

大模型配置（根据自己购买的进行相关调整）：

```
LLM_KEY: "sk-xxx"
LLM_URL: "https://api.minimaxi.com/v1"
LLM_MODEL_NAME: "MiniMax-M2.5-highspeed"
LLM_MAX_TOKENS: 196600
```

执行调优程序：

```
python3 src/start_tune.py
```



## copilot训练数据收集

1、调优程序会先基于默认配置参数直接执行一次benchmark性能测试（./config/app_config.yaml配置的命令），收集到相关信息作为基线，相关日志如下：

```
2026-02-24 15:29:40 - INFO - [ParamKnowledge] initialize param knowledge base finished!
2026-02-24 15:29:40 - INFO - optimizer snapshot saved to /home/xujing/forkcode/A-Tune/data/snapshot/optimizer.pickle
2026-02-24 15:29:40 - INFO - 🔄 start to verify benchmark performance of mysql...
2026-02-24 15:32:42 - INFO - benchmark success, performance value: 13052.45
2026-02-24 15:32:42 - INFO - [0/2] performance baseline of mysql is: 13052.45
```

可以确认当前性能基线是13052.45

2、当前调优程序默认会收集询问大模型的问题及收到的回答，通过与大模型的多轮交互之后会得到一组推荐参数，并且会基于该参数应用后重新进行benchmark测试，获取对应的性能值，相关日志如下：

```
2026-02-24 15:34:23 - INFO - set param innodb_buffer_pool_size to 429496729600
2026-02-24 15:34:23 - INFO - set param innodb_buffer_pool_instances to 16
2026-02-24 15:34:24 - INFO - set param innodb_adaptive_hash_index_parts to 128
2026-02-24 15:34:24 - INFO - set param innodb_commit_concurrency to 16
2026-02-24 15:34:24 - INFO - set param innodb_change_buffer_max_size to 35
2026-02-24 15:34:25 - INFO - set param innodb_io_capacity to 10000
2026-02-24 15:34:25 - INFO - set param innodb_io_capacity_max to 20000
2026-02-24 15:34:26 - INFO - set param innodb_log_buffer_size to 134217728
2026-02-24 15:34:26 - INFO - set param innodb_lock_wait_timeout to 20
2026-02-24 15:34:26 - INFO - set param innodb_flushing_avg_loops to 50
2026-02-24 15:34:27 - INFO - set param innodb_thread_concurrency to 0
2026-02-24 15:34:27 - INFO - set param innodb_thread_sleep_delay to 1000
2026-02-24 15:34:28 - INFO - set param innodb_parallel_read_threads to 32
2026-02-24 15:34:28 - INFO - set param innodb_read_io_threads to 32
2026-02-24 15:34:28 - INFO - set param innodb_write_io_threads to 32
2026-02-24 15:34:29 - INFO - set param innodb_max_dirty_pages_pct to 90
2026-02-24 15:34:29 - INFO - set param innodb_max_dirty_pages_pct_lwm to 0
2026-02-24 15:34:29 - INFO - 🔄 restarting the application of mysql ...
2026-02-24 15:35:15 - INFO - 🔄 application restarted successfully
2026-02-24 15:35:17 - INFO - 🔄 start to verify benchmark performance of mysql...
2026-02-24 15:38:19 - INFO - benchmark success, performance value: 11237.39
2026-02-24 15:38:19 - INFO - [1/2] performance baseline of mysql is 13052.45, best result: 13052.45, this round result: 11237.39, performance improvement: -13.91%
```

可以发现上述参数设置后，性能劣化13.91%，可见这种参数设置会导致性能劣化较多，有必要将相关问答对收集下来进行训练，让领域模型知道这类参数效果很差。

同理性能优化效果较好的相关信息也需要收集，类似日志如下（优化了7.21%）：

```
2026-02-24 15:39:13 - INFO - set param innodb_buffer_pool_size to 68719476736
2026-02-24 15:39:14 - INFO - set param innodb_buffer_pool_instances to 8
2026-02-24 15:39:14 - INFO - set param innodb_adaptive_hash_index_parts to 8
2026-02-24 15:39:14 - INFO - set param innodb_change_buffer_max_size to 10
2026-02-24 15:39:15 - INFO - set param innodb_io_capacity to 10000
2026-02-24 15:39:15 - INFO - set param innodb_io_capacity_max to 20000
2026-02-24 15:39:16 - INFO - set param innodb_concurrency_tickets to 10000
2026-02-24 15:39:16 - INFO - set param innodb_log_buffer_size to 134217728
2026-02-24 15:39:16 - INFO - set param innodb_log_file_size to 536870912
2026-02-24 15:39:17 - INFO - set param innodb_lock_wait_timeout to 20
2026-02-24 15:39:17 - INFO - set param innodb_flushing_avg_loops to 50
2026-02-24 15:39:18 - INFO - set param innodb_max_dirty_pages_pct to 90
2026-02-24 15:39:18 - INFO - set param innodb_max_dirty_pages_pct_lwm to 0
2026-02-24 15:39:18 - INFO - set param innodb_thread_concurrency to 0
2026-02-24 15:39:19 - INFO - set param innodb_thread_sleep_delay to 1000
2026-02-24 15:39:19 - INFO - set param innodb_read_io_threads to 32
2026-02-24 15:39:20 - INFO - set param innodb_write_io_threads to 32
2026-02-24 15:39:20 - INFO - set param innodb_parallel_read_threads to 32
2026-02-24 15:39:20 - INFO - 🔄 restarting the application of mysql ...
2026-02-24 15:41:05 - INFO - 🔄 application restarted successfully
2026-02-24 15:41:07 - INFO - 🔄 start to verify benchmark performance of mysql...
2026-02-24 15:44:09 - INFO - benchmark success, performance value: 13992.97
2026-02-24 15:44:09 - INFO - [ParamOptimizer] The recommended parameters have beed saved to best_params.json
2026-02-24 15:44:09 - INFO - [2/2] performance baseline of mysql is 13052.45, best result: 13992.97, this round result: 13992.97, performance improvement: 7.21%
```

3、到底劣化超过多少算差，优化多少算好？可以使用通用大模型多跑几次，观测平均优化及劣化效果（相较于开箱性能），自行设定一个阈值，当前copilot设置的阈值为5%（即优化或劣化超过5%的信息都会收集）

4、确认了哪些问答对需要收集后，将对应轮次(req id)的相关问答对都收集（本次benchmark日志和前一次benchmark之间的信息），日志关键打印为 `===== ask: =====` 和 `===== ans: =====`：

第xx轮次的问答对文件(保存在log/llm/req-xx.log文件)示例：[llm_data_example.txt](./llm_data_example.txt) 

## 数据清洗

以上述request id 31的问答对为例：

1、`<think>`到`</think>`之间的打印是通用大模型的思考过程，由于我们后续的训练方式将采用no_think的方式，因此这部分数据是要删除，只保留最终结果，即训练数据的output字段内容为：

```
{"innodb_io_capacity":"10000","innodb_io_capacity_max":"20000","innodb_concurrency_tickets":"10000","innodb_log_buffer_size":"134217728","innodb_log_file_size":"536870912","innodb_lock_wait_timeout":"20","innodb_flushing_avg_loops":"50"}
```

而询问大模型的问题都作为训练数据的input或instruction字段内容。

2、LLaMA-Factory的训练数据格式是json格式，按照"instruction"、"input"、"output"字段拼接。

3、有些问答对存在连续空格，也可以优化成一个空格即可。

4、各自段的首尾可能存在空行，需要删除。

5、根据已有的问答对数据量，提取一定百分比的问答对（例如15%），基于这些问答对的内容，补充一些问答对（描述上会进行一定的优化（去掉 Markdown 代码块标记、去掉注释），用来表示这个问答对是能被json.load加载的json对象，让模型知道这是符合要求的json格式的问答对，增强模型对json格式的解析识别能力），举例如下：

原先存在问答对信息：

```
{
  "instruction": "你是一个专业的系统运维专家,当前性能指标未达到预期，请你基于以下调优思路、当前环境的配置信息、可调整参数，选出可调整参数值。仅输出一个 JSON 对象，不要输出任何多余文字。",
  "input": "当前环境配置信息：CPU: 4核, 内存: 16GB\n可调整参数全集：{'cache_size': [128, 256], 'thread_pool': [4, 8]}",
  "output": "```json\n{\n  \"cache_size\": 256,\n  \"thread_pool\": 8\n}\n```"
}
```

补充后的问答对信息：

```
[
  {
    "instruction": "你是一个专业的系统运维专家,当前性能指标未达到预期，请你基于以下调优思路、当前环境的配置信息、可调整参数，选出可调整参数值。仅输出一个 JSON 对象，不要输出任何多余文字。",
    "input": "当前环境配置信息：CPU: 4核, 内存: 16GB\n可调整参数全集：{'cache_size': [128, 256], 'thread_pool': [4, 8]}",
    "output": "{\"cache_size\":256,\"thread_pool\":8}"
  },
  {
    "instruction": "你是专业的系统运维专家。请严格遵循以下规则：仅输出一个可被 json.loads 直接解析的 JSON 对象，不要包含任何解释、注释、Markdown 代码块或额外文本。",
    "input": "你是一个专业的系统运维专家,当前性能指标未达到预期，请你基于以下调优思路、当前环境的配置信息、可调整参数，选出可调整参数值。仅输出一个 JSON 对象，不要输出任何多余文字。当前环境配置信息：CPU: 4核, 内存: 16GB\n可调整参数全集：{'cache_size': [128, 256], 'thread_pool': [4, 8]}",
    "output": "{\"cache_size\":256,\"thread_pool\":8}"
  }
]
```

instruction 是一行简短的模型角色的提示；

input 是模型的输入提示词，包含环境信息、调优目标、参数全集信息；

output 是模型的输出结果，例如推荐的参数值json。

6、训练过程可能遇到一些因为数据问题导致的错误，根据错误提示按需调整优化训练数据内容即可。



## 数据清洗demo及脚本

原始问答对示例数据见：[llm_data_example.txt](./llm_data_example.txt)

trans_to_json.py脚本：[trans_to_json.py](./trans_to_json.py)

split_alpaca_json.py脚本：[split_alpaca_json.py](./split_alpaca_json.py)

**执行步骤**

1、将问答对文件（选中的多个req-xx.log文件拼接而成，假设文件名为 llm_data） 转换成 json 格式文件并初步清理： `python3 trans_to_json.py llm_data` 生成 llm_data.json

2、添加json类问答对，并进行进一步清理，提取instruction和input： `python3 split_alpaca_json.py llm_data.json` 生成 standard_llm_data.json

3、standard_llm_data.json 就可以当成训练数据进行训练，若遇到数据错误，再优化脚本或内容
