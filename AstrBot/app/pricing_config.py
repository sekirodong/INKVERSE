"""
墨见浮生 - 功能定价策略配置
所有价格以墨币为单位

定价原则：
1. 基础功能免费或低价（引流）
2. 高级功能适中定价（核心收入）
3. 会员享受折扣（促进订阅）
"""

# 功能定价表（墨币）
FEATURE_PRICES = {
    # 玄学功能 - 深度分析
    'bazi_basic': 480,          # 八字排盘 AI 详批（等效 48 元）
    'bazi_advanced': 480,       # 八字排盘（详细解读）- 同价
    'bazi_yearly': 480,         # 八字流年运势 - 同价
    
    # 轻量占卜 - 塔罗
    'tarot_single': 80,         # AETHERIA 塔罗（单牌指引）（等效 8 元）
    'tarot_three': 180,         # AETHERIA 塔罗（复杂牌阵）（等效 18 元）
    'tarot_celtic': 180,        # 凯尔特十字牌阵（等效 18 元）
    'tarot_daily': 0,           # 每日指引（免费）
    'tarot_inquiry': 80,        # 专项问答（等效 8 元）
    
    # 轻量占卜 - 数字能量学
    'numerology_basic': 299,    # 灵宫九数（数字能量学）（等效 29.9 元）
    'numerology_advanced': 299, # 九数生命密码（详细）- 同价
    
    # 心理测试
    'mbti_test': 0,             # MBTI 测试（免费引流）
    'mbti_report': 99,          # MBTI 深度解析档案（等效 9.9 元）
    
    # AI 功能 - 灵魂调色师
    'soul_colorist_session': 80,  # 灵魂调色师（等效 8 元）
    'soul_colorist_report': 80,   # 灵魂调色师完整报告 - 同价
    
    'ai_fortune_daily': 80,     # AI 每日运势
    'ai_question': 80,          # AI 专项问答
    
    # 社交功能
    'peach_blossom_match': 180,  # 桃花潭匹配
    'peach_blossom_report': 280, # 桃花潭深度报告
    
    # 灵魂卷轴
    'soul_report_generate': 180, # 生成灵魂卷轴
    'soul_report_view': 0,       # 查看已生成的卷轴（免费）
}

# 会员折扣（VIP 统一八折）
MEMBERSHIP_DISCOUNTS = {
    'monthly': 0.8,    # 月卡 8 折
    'quarterly': 0.8,  # 季卡 8 折
    'yearly': 0.8,     # 年卡 8 折
}

# 免费额度（新用户注册赠送）
FREE_COINS_ON_REGISTER = 200

# 每日签到奖励
DAILY_CHECKIN_REWARD = 5

# 功能分类（用于前端展示）
FEATURE_CATEGORIES = {
    '玄学探索': ['bazi_basic', 'bazi_advanced', 'bazi_yearly', 
                'tarot_single', 'tarot_three', 'tarot_celtic',
                'tarot_daily', 'tarot_inquiry',
                'numerology_basic', 'numerology_advanced'],
    
    '心理测试': ['mbti_test', 'mbti_report'],
    
    'AI 对话': ['soul_colorist_session', 'soul_colorist_report',
               'ai_fortune_daily', 'ai_question'],
    
    '社交匹配': ['peach_blossom_match', 'peach_blossom_report'],
    
    '灵魂卷轴': ['soul_report_generate', 'soul_report_view'],
}

# 功能显示名称
FEATURE_NAMES = {
    'bazi_basic': '八字排盘 AI 详批',
    'bazi_advanced': '八字排盘（详细解读）',
    'bazi_yearly': '八字流年运势',
    'tarot_single': 'AETHERIA 塔罗（单牌指引）',
    'tarot_three': 'AETHERIA 塔罗（复杂牌阵）',
    'tarot_celtic': 'AETHERIA 塔罗（凯尔特十字）',
    'tarot_daily': 'AETHERIA 塔罗（每日指引）',
    'tarot_inquiry': 'AETHERIA 塔罗（专项问答）',
    'numerology_basic': '灵宫九数（数字能量学）',
    'numerology_advanced': '灵宫九数（深度解析）',
    'mbti_test': 'MBTI 性格测试',
    'mbti_report': 'MBTI 深度解析档案（等效 9.9 元）',
    'soul_colorist_session': '灵魂调色师',
    'soul_colorist_report': '灵魂调色师完整报告',
    'ai_fortune_daily': 'AI 每日运势',
    'ai_question': 'AI 专项问答',
    'peach_blossom_match': '桃花潭匹配',
    'peach_blossom_report': '桃花潭深度报告',
    'soul_report_generate': '生成灵魂卷轴',
    'soul_report_view': '查看灵魂卷轴',
}

# 功能描述
FEATURE_DESCRIPTIONS = {
    'bazi_basic': '根据出生时间排出八字命盘，AI 深度解读性格、事业、感情等方面（等效 48 元）',
    'bazi_advanced': '详细解读八字命盘，包含性格、事业、感情等方面',
    'bazi_yearly': '分析流年运势，预测未来一年的运势走向',
    'tarot_single': '抽取一张塔罗牌，获得简单指引（等效 8 元）',
    'tarot_three': '三张牌阵或复杂牌阵，深入了解过去、现在、未来（等效 18 元）',
    'tarot_celtic': '凯尔特十字牌阵，全方位解读当前状况（等效 18 元）',
    'tarot_daily': '每日塔罗指引，获得今日运势（免费）',
    'tarot_inquiry': '专项问答塔罗占卜，针对性解答你的问题（等效 8 元）',
    'numerology_basic': '根据生日计算生命密码，了解数字能量（等效 28 元）',
    'numerology_advanced': '详细解读生命密码，包含天赋、挑战、人生课题',
    'mbti_test': '16 型人格测试，了解你的性格类型（免费）',
    'mbti_report': '深度解读 MBTI 类型，包含职业建议、人际关系等（等效 9.9 元）',
    'soul_colorist_session': '与 AI 墨墨进行一次深度心灵对话（等效 8 元）',
    'soul_colorist_report': '生成完整的心灵探索报告',
    'ai_fortune_daily': 'AI 生成今日运势，包含幸运色、幸运数字等',
    'ai_question': '向 AI 提问任何关于命理、心理的问题',
    'peach_blossom_match': '基于性格和命理进行一次智能匹配',
    'peach_blossom_report': '生成详细的桃花运势报告',
    'soul_report_generate': '生成专属的灵魂卷轴，永久保存',
    'soul_report_view': '查看已生成的灵魂卷轴',
}


def get_feature_price(feature_key: str, has_membership: bool = False,
                     membership_type: str = None) -> int:
    """
    获取功能价格（考虑会员折扣）。
    使用 Decimal + ROUND_HALF_UP 避免浮点截断造成的累计偏差。
    """
    from decimal import Decimal, ROUND_HALF_UP

    base_price = FEATURE_PRICES.get(feature_key, 0)

    if has_membership and membership_type in MEMBERSHIP_DISCOUNTS:
        discount = MEMBERSHIP_DISCOUNTS[membership_type]
        result = (Decimal(str(base_price)) * Decimal(str(discount))).quantize(
            Decimal('1'), rounding=ROUND_HALF_UP
        )
        return int(result)

    return base_price


def get_all_prices() -> dict:
    """获取所有功能的价格列表"""
    return {
        'prices': FEATURE_PRICES,
        'categories': FEATURE_CATEGORIES,
        'names': FEATURE_NAMES,
        'descriptions': FEATURE_DESCRIPTIONS,
        'membership_discounts': MEMBERSHIP_DISCOUNTS
    }
