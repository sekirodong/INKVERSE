"""
塔罗元素尊贵法则计算引擎 (Elemental Dignities Engine)
基于黄金黎明协会（Golden Dawn）的 Book T 体系，
预计算牌阵中的元素交互关系并注入 Prompt 上下文。
"""

from typing import List, Dict, Optional, Tuple


# =============================================================================
# 元素基础定义
# =============================================================================

# 四元素属性
ELEMENTS = {
    "fire": {"name": "火", "polarity": "active", "keywords": "行动力、热情、意志、灵感、爆发力"},
    "water": {"name": "水", "polarity": "passive", "keywords": "情感、直觉、潜意识、包容、人际关系"},
    "air": {"name": "风", "polarity": "active", "keywords": "逻辑、智力、思维、沟通、冲突与切割"},
    "earth": {"name": "土", "polarity": "passive", "keywords": "物质、身体、现实基础、稳定性、资源"},
}

# 元素交互矩阵（基于文档第20-26行的黄金黎明体系）
ELEMENT_INTERACTIONS = {
    # 同元素 = 极强化
    ("fire", "fire"): ("extreme_strong", "能量倍增。双火叠加带来极强的激情与行动力——这是创造奇迹的燃料，善用它、为它修建河道，将爆发力转化为持久的推进力"),
    ("water", "water"): ("extreme_strong", "能量倍增。双水叠加赋予你极敏锐的情感直觉——这份深邃的感受力是你的天赋，试着为它找到表达的出口，让柔软成为力量"),
    ("air", "air"): ("extreme_strong", "能量倍增。双风叠加带来极强的逻辑洞察——你的思维像一把锋利的剑，将纷繁复杂的局面切割清晰，记得给自己留出行动的空间"),
    ("earth", "earth"): ("extreme_strong", "能量倍增。双土叠加筑造了坚实的基础——你的踏实与耐心是最珍贵的品质，在稳定中也可以尝试打开一扇新的窗"),

    # 友好 = 相生（主动+主动 或 被动+被动）
    ("fire", "air"): ("friendly", "风助火势，火风相生。创造力与行动力的美妙共振——思维点燃行动，灵感与执行力完美协同"),
    ("air", "fire"): ("friendly", "风助火势，火风相生。创造力与行动力的美妙共振——思维点燃行动，灵感与执行力完美协同"),
    ("water", "earth"): ("friendly", "水润土壤，水土相生。情感与物质基础的温暖同盟——理想有了落脚点，内心的柔软被现实的力量守护"),
    ("earth", "water"): ("friendly", "水润土壤，水土相生。情感与物质基础的温暖同盟——理想有了落脚点，内心的柔软被现实的力量守护"),

    # 中立 = 互补但不完全交融
    ("fire", "earth"): ("neutral", "火与土并肩前行。行动力在现实中找到着力点，热情与务实的碰撞正在酝酿踏实而有力的突破"),
    ("earth", "fire"): ("neutral", "火与土并肩前行。行动力在现实中找到着力点，热情与务实的碰撞正在酝酿踏实而有力的突破"),
    ("air", "water"): ("neutral", "风与水各自流淌。理智与情感在寻找交汇——这是一个倾听内心、同时保持清晰头脑的好时机"),
    ("water", "air"): ("neutral", "风与水各自流淌。理智与情感在寻找交汇——这是一个倾听内心、同时保持清晰头脑的好时机"),

    # 相克 = 成长张力
    ("fire", "water"): ("hostile", "火与水的对话。热情与情感之间的拉扯——这份张力其实是在邀请你找到激情与内心平静的平衡点，让两种力量各得其所"),
    ("water", "fire"): ("hostile", "火与水的对话。热情与情感之间的拉扯——这份张力其实是在邀请你找到激情与内心平静的平衡点，让两种力量各得其所"),
    ("air", "earth"): ("hostile", "风与土的碰撞。理想与现实之间的对话——这不是僵局，而是邀请你将高远的想法转化为一个最小的、今天就能迈出的行动"),
    ("earth", "air"): ("hostile", "风与土的碰撞。理想与现实之间的对话——这不是僵局，而是邀请你将高远的想法转化为一个最小的、今天就能迈出的行动"),
}

# 大阿尔卡纳的元素归属（基于黄金黎明体系的经典对应）
MAJOR_ARCANA_ELEMENTS = {
    0: "air",       # 愚者 - 风
    1: "air",       # 魔术师 - 水星/风
    2: "water",     # 女祭司 - 月亮/水
    3: "earth",     # 皇后 - 金星/土
    4: "fire",      # 皇帝 - 白羊/火
    5: "earth",     # 教皇 - 金牛/土
    6: "air",       # 恋人 - 双子/风
    7: "water",     # 战车 - 巨蟹/水
    8: "fire",      # 力量 - 狮子/火
    9: "earth",     # 隐者 - 处女/土
    10: "fire",     # 命运之轮 - 木星/火
    11: "air",      # 正义 - 天秤/风
    12: "water",    # 倒吊人 - 海王星/水
    13: "water",    # 死神 - 天蝎/水
    14: "fire",     # 节制 - 射手/火
    15: "earth",    # 恶魔 - 摩羯/土
    16: "fire",     # 塔 - 火星/火
    17: "air",      # 星星 - 水瓶/风
    18: "water",    # 月亮 - 双鱼/水
    19: "fire",     # 太阳 - 太阳/火
    20: "fire",     # 审判 - 冥王星/火
    21: "earth",    # 世界 - 土星/土
}

# 小阿尔卡纳花色元素映射
SUIT_ELEMENTS = {
    "wands": "fire",      # 权杖 - 火
    "cups": "water",      # 圣杯 - 水
    "swords": "air",      # 宝剑 - 风
    "pentacles": "earth", # 星币 - 土
}


def get_card_element(card: dict) -> Optional[str]:
    """获取一张牌的元素属性"""
    # 如果牌面数据已标注元素，直接使用
    if card.get("element"):
        return card["element"]

    # 根据花色推断（小阿尔卡纳和宫廷牌）
    suit = card.get("suit")
    if suit and suit in SUIT_ELEMENTS:
        return SUIT_ELEMENTS[suit]

    # 根据 ID 推断（大阿尔卡纳）
    card_id = card.get("id")
    if card_id is not None and card_id in MAJOR_ARCANA_ELEMENTS:
        return MAJOR_ARCANA_ELEMENTS[card_id]

    return None


def analyze_elemental_dignities(cards: List[dict]) -> List[dict]:
    """
    分析相邻牌的元素尊贵法则交互关系。

    对于牌阵中每一对相邻牌，计算它们的元素交互状态。

    Returns:
        交互关系列表，每项包含 pair, elements, interaction_type, meaning
    """
    dignities = []

    for i in range(len(cards) - 1):
        card_a = cards[i]
        card_b = cards[i + 1]

        elem_a = get_card_element(card_a)
        elem_b = get_card_element(card_b)

        if not elem_a or not elem_b:
            continue

        interaction = ELEMENT_INTERACTIONS.get((elem_a, elem_b))
        if not interaction:
            continue

        interaction_type, meaning = interaction

        # 元素中文名
        elem_a_cn = ELEMENTS.get(elem_a, {}).get("name", elem_a)
        elem_b_cn = ELEMENTS.get(elem_b, {}).get("name", elem_b)

        # 交互类型中文
        type_labels = {
            "extreme_strong": "🔥 极强 — 同元素力量倍增",
            "friendly": "✨ 相生 — 美妙协同",
            "neutral": "⚖️ 互补 — 各展所长",
            "hostile": "💫 张力 — 成长的邀请",
        }

        dignities.append({
            "pair": f"{card_a.get('name', '')}({elem_a_cn}) ↔ {card_b.get('name', '')}({elem_b_cn})",
            "elements": f"{elem_a_cn} + {elem_b_cn}",
            "interaction_type": interaction_type,
            "interaction": type_labels.get(interaction_type, "未知"),
            "meaning": meaning,
        })

    return dignities


def calculate_element_distribution(cards: List[dict]) -> dict:
    """
    统计牌阵中的四元素分布，检测缺失/泛滥。

    Returns:
        {
            "fire": {"count": N, "name": "火", "status": "..."},
            "water": {"count": N, "name": "水", "status": "..."},
            ...
        }
    """
    counts = {"fire": 0, "water": 0, "air": 0, "earth": 0}
    total = 0

    for card in cards:
        elem = get_card_element(card)
        if elem and elem in counts:
            counts[elem] += 1
            total += 1

    distribution = {}
    for elem, count in counts.items():
        info = ELEMENTS.get(elem, {})
        status = ""

        if total > 0:
            ratio = count / total
            if count == 0:
                status = f"完全缺失 — {_get_absence_meaning(elem)}"
            elif ratio >= 0.5:
                status = f"严重泛滥 — {_get_excess_meaning(elem)}"
            elif ratio >= 0.4 and total >= 5:
                status = f"偏多 — 注意{info.get('name', '')}元素过度集中"
            elif count == 1 and total >= 5:
                status = f"偏少 — {info.get('name', '')}元素能量薄弱"

        distribution[elem] = {
            "count": count,
            "name": info.get("name", elem),
            "polarity": info.get("polarity", ""),
            "keywords": info.get("keywords", ""),
            "status": status,
        }

    return distribution


def _get_absence_meaning(element: str) -> str:
    """获取元素缺失的含义——以成长方向表达"""
    meanings = {
        "fire": "内在的火种正在等待被点燃——试着找到那件让你心跳加速的事，从一个最小的行动开始",
        "water": "情感的河流渴望流动——允许自己柔软，试着对一个信任的人说出内心真实的感受",
        "air": "思维正在寻找清晰的方向——给自己一个安静思考的空间，把纷乱的念头写下来，答案会自然浮现",
        "earth": "双脚渴望踏实的大地——先迈出最小的一步，哪怕只是列一份简单的行动清单，根基就从这里开始",
    }
    return meanings.get(element, "")


def _get_excess_meaning(element: str) -> str:
    """获取元素泛滥的含义——以引导方向表达"""
    meanings = {
        "fire": "你的热情是珍贵的燃料，但此刻需要为它修建河道——试着将冲劲转化为有节奏的推进，给自己留出反思的呼吸空间",
        "water": "你的感受力是一份深邃的天赋，但此刻需要一个锚点——试着用一件具体的事情来稳定内心，让情感成为指引而非漩涡",
        "air": "你的思维像一把锋利的剑，但此刻需要收剑入鞘——选择一个最重要的想法，把它变成行动，其余的可以先放下",
        "earth": "你的稳重是坚实的基座，但此刻可以试着打开一扇窗——给自己一点冒险的许可，变化中也蕴藏着美好的可能",
    }
    return meanings.get(element, "")


def calculate_arcana_ratio(cards: List[dict]) -> dict:
    """
    计算大/小阿尔卡纳和宫廷牌的比例。

    Returns:
        {"major": N, "minor": N, "court": N, "interpretation": "..."}
    """
    major = 0
    minor = 0
    court = 0

    for card in cards:
        arcana = card.get("arcana", "")
        if arcana == "major":
            major += 1
        elif arcana == "court":
            court += 1
        else:
            minor += 1

    total = major + minor + court
    interpretation = ""

    if total > 0:
        major_ratio = major / total
        court_ratio = court / total

        if major_ratio >= 0.6:
            interpretation = "大阿尔卡纳占比显著偏高——这意味着生命中正有深层的力量在推动着你，一个重要的转变正在酝酿。这是灵魂在向你发出召唤，值得认真倾听。"
        elif major_ratio == 0 and total >= 3:
            interpretation = "牌阵以小阿尔卡纳为主——好消息是，答案就在你能触及的日常当中。聚焦于具体行动和眼前的细节，你会找到清晰的方向。"
        elif minor / total >= 0.7 and total >= 5:
            interpretation = "小阿尔卡纳占据主导——当下最有效的策略是脚踏实地，从可控的小事做起，积累的力量终将汇成大河。"

        if court_ratio >= 0.3 and total >= 3:
            if interpretation:
                interpretation += " "
            interpretation += "宫廷牌占比偏高，提示身边的人际关系正在你的课题中扮演重要角色——这是一个审视自身在关系中的位置、收回个人力量的好时机。"

    return {
        "major": major,
        "minor": minor,
        "court": court,
        "total": total,
        "interpretation": interpretation,
    }


def detect_imbalances(cards: List[dict]) -> List[str]:
    """
    综合检测牌阵中的能量失衡点。

    Returns:
        失衡预警列表
    """
    warnings = []

    # 元素分布失衡
    distribution = calculate_element_distribution(cards)
    for elem, data in distribution.items():
        if data["status"]:
            warnings.append(data["status"])

    # 逆位比例
    reversed_count = sum(1 for c in cards if c.get("is_reversed"))
    if len(cards) > 0:
        reversed_ratio = reversed_count / len(cards)
        if reversed_ratio >= 0.6:
            warnings.append(
                f"逆位牌占比 {reversed_count}/{len(cards)}（{reversed_ratio:.0%}），"
                "整体能量正在向内收敛与转化——这不是阻碍，而是内在力量重新校准的过程。"
                "就像种子在破土前需要在黑暗中积蓄力量，你正在为下一次绽放做准备"
            )
        elif reversed_ratio == 0 and len(cards) >= 3:
            warnings.append(
                "全部正位，能量畅通而充沛——此刻你拥有极好的行动窗口，趁着这股顺流，勇敢地迈出下一步"
            )

    return warnings


def generate_full_analysis(cards: List[dict], spread_positions: List[str] = None) -> dict:
    """
    生成完整的元素分析上下文，用于注入 Prompt。

    Args:
        cards: 牌面数据列表
        spread_positions: 牌阵位置列表

    Returns:
        完整的分析结果字典
    """
    return {
        "element_distribution": calculate_element_distribution(cards),
        "arcana_ratio": calculate_arcana_ratio(cards),
        "elemental_dignities": analyze_elemental_dignities(cards),
        "imbalances": detect_imbalances(cards),
    }
