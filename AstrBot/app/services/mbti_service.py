"""
MBTI计算服务
提供MBTI性格类型计算、维度分析等功能
Requirements: 3.4, 3.7, 3.8
"""
from typing import Dict, List, Tuple, Optional


class MBTIService:
    """MBTI计算服务类"""
    
    # MBTI性格类型简短描述（用于向后兼容）
    TYPE_DESCRIPTIONS = {
        "INTJ": "建筑师 - 富有想象力和战略性的思想家，一切皆在计划之中。",
        "INTP": "逻辑学家 - 创新的发明家，对知识有着止不住的渴望。",
        "ENTJ": "指挥官 - 大胆、富有想象力且意志强大的领导者，总能找到或创造解决方法。",
        "ENTP": "辩论家 - 聪明好奇的思想家，不会放过任何智力上的挑战。",
        "INFJ": "提倡者 - 安静而神秘，鼓舞人心且不知疲倦的理想主义者。",
        "INFP": "调停者 - 诗意、善良的利他主义者，总是热情地为正义事业而努力。",
        "ENFJ": "主人公 - 有魅力鼓舞人心的领袖，能够吸引听众。",
        "ENFP": "竞选者 - 热情、有创造力、社交能力强的自由精神，总能找到理由微笑。",
        "ISTJ": "物流师 - 实际且注重事实的个人，可靠性不容怀疑。",
        "ISFJ": "守卫者 - 非常专注而温暖的守护者,时刻准备着保护爱着的人们。",
        "ESTJ": "总经理 - 出色的管理者，在管理事情或人的时候无与伦比。",
        "ESFJ": "执政官 - 极有同情心、受欢迎且关心他人的人，总是热心地帮助他人。",
        "ISTP": "鉴赏家 - 大胆而实际的实验家，擅长使用各种工具。",
        "ISFP": "探险家 - 灵活有魅力的艺术家，时刻准备着探索和体验新事物。",
        "ESTP": "企业家 - 聪明、精力充沛善于感知的人，真心享受生活在边缘。",
        "ESFP": "表演者 - 自发的、精力充沛和热情的表演者，生活在他们周围从不无聊。"
    }
    
    @staticmethod
    def get_detailed_description(personality_type: str) -> Optional[Dict]:
        """
        获取性格类型的详细描述
        从MBTI.txt文件中读取完整的性格分析
        
        Args:
            personality_type: MBTI性格类型，如"INTJ"
        
        Returns:
            包含详细描述的字典，如果获取失败则返回None
        """
        try:
            from app.services.mbti_descriptions import MBTIDescriptionService
            return MBTIDescriptionService.get_personality_description(personality_type)
        except Exception as e:
            # 如果获取详细描述失败，返回None，调用方可以使用简短描述
            print(f"获取详细描述失败: {e}")
            return None
    
    @staticmethod
    def calculate_mbti_result(answers: Dict[int, str]) -> Dict:
        """
        计算MBTI测试结果
        
        Args:
            answers: 答案字典，格式为 {question_id: 'A' or 'B'}
        
        Returns:
            {
                "personality_type": str,  # e.g., "INTJ"
                "dimensions": {
                    "EI": {"score": int, "percentage": int, "tendency": str},
                    "SN": {"score": int, "percentage": int, "tendency": str},
                    "TF": {"score": int, "percentage": int, "tendency": str},
                    "JP": {"score": int, "percentage": int, "tendency": str}
                },
                "description": str,
                "analysis": List[Dict]
            }
        
        Requirements: 3.4, 3.7
        """
        # 验证答案数量
        if len(answers) != 96:
            raise ValueError(f"答案数量不正确，期望96道题，实际{len(answers)}道")
        
        # 初始化得分
        scores = {
            'E': 0, 'I': 0,  # 1-24题
            'S': 0, 'N': 0,  # 25-48题
            'T': 0, 'F': 0,  # 49-72题
            'J': 0, 'P': 0   # 73-96题
        }
        
        # 计算每个维度的得分
        for question_id, answer in answers.items():
            qid = int(question_id)
            
            # 确定维度和选项对应的字母
            if 1 <= qid <= 24:  # EI维度
                if answer == 'A':
                    scores['E'] += 1
                else:
                    scores['I'] += 1
            elif 25 <= qid <= 48:  # SN维度
                if answer == 'A':
                    scores['S'] += 1
                else:
                    scores['N'] += 1
            elif 49 <= qid <= 72:  # TF维度
                if answer == 'A':
                    scores['T'] += 1
                else:
                    scores['F'] += 1
            elif 73 <= qid <= 96:  # JP维度
                if answer == 'A':
                    scores['J'] += 1
                else:
                    scores['P'] += 1
        
        # 计算性格类型
        personality_type = (
            ('E' if scores['E'] > scores['I'] else 'I') +
            ('S' if scores['S'] > scores['N'] else 'N') +
            ('T' if scores['T'] > scores['F'] else 'F') +
            ('J' if scores['J'] > scores['P'] else 'P')
        )
        
        # 计算各维度的详细信息
        dimensions = {
            'EI': MBTIService._calculate_dimension(scores['E'], scores['I'], 'E', 'I'),
            'SN': MBTIService._calculate_dimension(scores['S'], scores['N'], 'S', 'N'),
            'TF': MBTIService._calculate_dimension(scores['T'], scores['F'], 'T', 'F'),
            'JP': MBTIService._calculate_dimension(scores['J'], scores['P'], 'J', 'P')
        }
        
        # 生成维度分析
        analysis = MBTIService.get_dimension_analysis(dimensions)
        
        return {
            "personality_type": personality_type,
            "dimensions": dimensions,
            "description": MBTIService.TYPE_DESCRIPTIONS.get(
                personality_type,
                "独特的性格类型"
            ),
            "analysis": analysis
        }
    
    @staticmethod
    def _calculate_dimension(
        score_a: int,
        score_b: int,
        label_a: str,
        label_b: str
    ) -> Dict:
        """
        计算单个维度的详细信息
        
        Args:
            score_a: 第一个选项的得分
            score_b: 第二个选项的得分
            label_a: 第一个选项的标签
            label_b: 第二个选项的标签
        
        Returns:
            {
                "score": int,  # label_a的得分
                "percentage": int,  # label_a的百分比
                "tendency": str  # 倾向（label_a或label_b）
            }
        """
        total = score_a + score_b
        percentage = round((score_a / total) * 100) if total > 0 else 50
        tendency = label_a if percentage > 50 else (label_b if percentage < 50 else label_a)
        
        return {
            "score": score_a,
            "percentage": percentage,
            "tendency": tendency
        }
    
    @staticmethod
    def get_dimension_analysis(dimensions: Dict) -> List[Dict]:
        """
        生成维度分析
        根据维度百分比提供不同阶段的解读提示
        
        Requirements: 3.8, 3.9, 3.10, 3.11, 3.12
        
        Args:
            dimensions: 维度信息字典
        
        Returns:
            List of analysis dictionaries with:
            - dimension: 维度名称
            - percentage: 百分比
            - level: 解读级别 (extreme/strong/moderate/balanced)
            - interpretation: 解读文本
        """
        analyses = []
        
        # 维度解读模板
        interpretations = {
            'EI': {
                'extreme_e': "你是一个极度外向的人，从社交中获得巨大能量。你喜欢与人互动，在团队中往往扮演活跃的角色。",
                'extreme_i': "你是一个极度内向的人，独处是你充电的方式。你享受深度思考，在安静的环境中最能发挥创造力。",
                'strong_e': "你明显偏向外向，喜欢与人互动，但也需要一些独处时间来恢复精力。",
                'strong_i': "你明显偏向内向，享受独处时光，但也能在需要时进行社交活动。",
                'moderate_e': "你轻微偏向外向，能够在社交和独处之间找到平衡，但更倾向于与人相处。",
                'moderate_i': "你轻微偏向内向，能够在社交和独处之间找到平衡，但更享受独处时光。",
                'balanced': "你在外向和内向之间保持平衡，能够灵活切换，既能享受社交也能享受独处。"
            },
            'SN': {
                'extreme_s': "你极度关注具体细节和现实，相信眼见为实，擅长处理实际问题。",
                'extreme_n': "你极度依赖直觉和想象力，关注抽象概念和未来可能性，富有创新精神。",
                'strong_s': "你明显偏向实感，注重具体事实和经验，但也能理解抽象概念。",
                'strong_n': "你明显偏向直觉，喜欢探索可能性和模式，但也能关注实际细节。",
                'moderate_s': "你轻微偏向实感，在处理具体问题时更得心应手，但也有一定的想象力。",
                'moderate_n': "你轻微偏向直觉，喜欢思考未来和可能性，但也能脚踏实地。",
                'balanced': "你在实感和直觉之间保持平衡，既能关注细节也能看到大局。"
            },
            'TF': {
                'extreme_t': "你极度依赖逻辑思考，做决定时完全基于客观分析和公正性。",
                'extreme_f': "你极度重视情感和价值观，做决定时充分考虑对他人的影响。",
                'strong_t': "你明显偏向理性思考，但也能理解和考虑他人的感受。",
                'strong_f': "你明显偏向情感决策，但也能进行逻辑分析。",
                'moderate_t': "你轻微偏向理性，在决策时会权衡逻辑和情感因素。",
                'moderate_f': "你轻微偏向情感，在决策时会考虑人的因素，但也注重逻辑。",
                'balanced': "你在思考和情感之间保持平衡，能够综合考虑逻辑和人际因素。"
            },
            'JP': {
                'extreme_j': "你极度喜欢计划和组织，需要明确的结构和秩序才能感到安心。",
                'extreme_p': "你极度灵活和自发，喜欢保持开放的选项，享受随机应变的乐趣。",
                'strong_j': "你明显偏向有计划的生活方式，但也能适应一些变化。",
                'strong_p': "你明显偏向灵活的生活方式，但也能在需要时制定计划。",
                'moderate_j': "你轻微偏向有组织的方式，但也能接受一定的灵活性。",
                'moderate_p': "你轻微偏向灵活的方式，但也能在需要时保持条理。",
                'balanced': "你在判断和感知之间保持平衡，既能制定计划也能灵活应变。"
            }
        }
        
        for dim_key, dim_data in dimensions.items():
            percentage = dim_data['percentage']
            tendency = dim_data['tendency']
            
            # 确定解读级别
            if percentage >= 80 or percentage <= 20:
                level = 'extreme'
                if percentage >= 80:
                    interp_key = f'extreme_{tendency.lower()}'
                else:
                    # 百分比低于20，说明倾向于另一个字母
                    other_tendency = dim_key[1] if dim_key[0] == tendency else dim_key[0]
                    interp_key = f'extreme_{other_tendency.lower()}'
            elif percentage >= 65 or percentage <= 35:
                level = 'strong'
                if percentage >= 65:
                    interp_key = f'strong_{tendency.lower()}'
                else:
                    other_tendency = dim_key[1] if dim_key[0] == tendency else dim_key[0]
                    interp_key = f'strong_{other_tendency.lower()}'
            elif percentage >= 55 or percentage <= 45:
                level = 'moderate'
                if percentage >= 55:
                    interp_key = f'moderate_{tendency.lower()}'
                else:
                    other_tendency = dim_key[1] if dim_key[0] == tendency else dim_key[0]
                    interp_key = f'moderate_{other_tendency.lower()}'
            else:
                level = 'balanced'
                interp_key = 'balanced'
            
            interpretation = interpretations.get(dim_key, {}).get(
                interp_key,
                "暂无解读"
            )
            
            analyses.append({
                "dimension": dim_key,
                "percentage": percentage,
                "level": level,
                "interpretation": interpretation
            })
        
        return analyses
