"""Day 2.5 小实验：让用例在调用 API 之前失败，观察 raw_metrics.json 记录成什么样。"""


def test_fail_demo():
    # 故意失败：此时还没有任何 API 调用
    assert False, "故意失败：观察失败用例的 api_calls / total_tokens 是几"
