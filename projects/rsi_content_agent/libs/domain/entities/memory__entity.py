import re
from dataclasses import dataclass

@dataclass(frozen=True)
class MemoryEntity:
    """Source statements are evidence, never automatically repository policy."""

    def classify(self, text: str) -> tuple[str, str]:
        # Keep questions and quotations as context, not asserted preferences.
        plain = text.strip()
        if plain.startswith(('>', '“', '「', '他说', '模型说', '你说')) or plain.endswith(('?', '？', '么', '吗')):
            return 'context', '提问或引用；不推断为已确认要求'
        if re.search(r'采用这[个版]|这版可以|这个问题解决了|就用这[个版]|改得对|这样就对了|通过这版|可以了', plain):
            return 'acceptance', '用户明确表达认可；仅关联本轮候选，不推广其他任务'
        if re.search(r'不对|不合理|不自然|不会这样|不应该|太机械|太啰嗦|改成|改为|纠正|问题是|不要|别再|删掉|删除|我不喜欢|应该是', plain):
            return 'correction', '检测到纠正或否定信号；保留原话供相关任务判断'
        if re.search(r'以后|记住|牢记|默认|我喜欢|我希望|每次|始终', plain):
            return 'preference', '检测到偏好信号；适用范围尚需结合上下文'
        return 'context', '普通对话保留检索，不自动提炼规则'

    def review(self, action: str, scope: str, text: str) -> None:
        if action not in ('accept', 'reject', 'restore'):
            raise ValueError('未知经验操作')
        if not text.strip() or len(text) > 12000:
            raise ValueError('经验内容应为 1–12000 字')
        if not scope or len(scope) > 200:
            raise ValueError('请选择有效适用范围')

