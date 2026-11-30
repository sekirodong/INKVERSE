"""
MBTI性格详细描述服务
从MBTI.txt文件解析并提供详细的性格分析
"""
import os
import re
from typing import Dict, Optional


class MBTIDescriptionService:
    """MBTI详细描述服务类"""
    
    # 缓存解析后的描述数据
    _descriptions_cache: Optional[Dict[str, Dict]] = None
    
    @classmethod
    def _parse_mbti_file(cls) -> Dict[str, Dict]:
        """
        解析MBTI.txt文件，提取所有性格类型的详细描述
        
        Returns:
            {
                "INTJ": {
                    "core": str,  # 性格核心
                    "cognitive_functions": str,  # 认知功能解析（完整文本）
                    "talents_and_shadows": str,  # 天赋与潜在阴影
                    "scenarios": str,  # 场景深度剖析（完整文本）
                    "soul_message": str,  # 成长密钥
                    "full_description": str  # 完整描述（用于个性建议）
                },
                ...
            }
        """
        # 获取MBTI.txt文件路径（项目根目录）
        from flask import current_app
        
        # 尝试多个可能的路径
        possible_paths = [
            # 当前工作目录的上级目录（AstrBot/AstrBot -> AstrBot）
            os.path.join(os.path.dirname(current_app.root_path), 'MBTI.txt'),
            # 当前工作目录的上上级目录（AstrBot/AstrBot/app -> AstrBot）
            os.path.join(os.path.dirname(os.path.dirname(current_app.root_path)), 'MBTI.txt'),
            # 当前工作目录
            os.path.join(os.getcwd(), 'MBTI.txt'),
            # 当前工作目录的上级
            os.path.join(os.path.dirname(os.getcwd()), 'MBTI.txt'),
        ]
        
        mbti_file_path = None
        for path in possible_paths:
            if os.path.exists(path):
                mbti_file_path = path
                break
        
        if not mbti_file_path:
            raise FileNotFoundError(
                f"MBTI.txt文件不存在。已尝试以下路径:\n" + 
                "\n".join(f"  - {p}" for p in possible_paths)
            )
        
        descriptions = {}
        
        with open(mbti_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 按性格类型分割（使用"***"作为分隔符）
        type_sections = re.split(r'\n\*\*\*\n', content)
        
        for section in type_sections:
            if not section.strip():
                continue
            
            # 提取性格类型（如"[INTJ] 性格核心：孤独的战略大师"）
            type_match = re.search(r'\[([A-Z]{4})\]\s*性格核心[：:]\s*(.+?)$', section, re.MULTILINE)
            if not type_match:
                continue
            
            personality_type = type_match.group(1)
            core_title = type_match.group(2).strip()
            
            # 提取认知功能解析部分（从"认知功能解析："到"💫"之前）
            cognitive_match = re.search(
                r'认知功能解析[：:]\s*(.+?)(?=💫)', 
                section, 
                re.DOTALL
            )
            cognitive_functions = cognitive_match.group(1).strip() if cognitive_match else ""
            
            # 提取天赋与潜在阴影部分（从"💫"到"💎"之前）
            talents_match = re.search(
                r'💫\s*' + re.escape(personality_type) + r'\s*的天赋与潜在阴影\s*(.+?)(?=💎)', 
                section, 
                re.DOTALL
            )
            talents_and_shadows = talents_match.group(1).strip() if talents_match else ""
            
            # 提取成长密钥部分（从"💎"开始到结尾）
            soul_match = re.search(
                r'💎\s*给\s*' + re.escape(personality_type) + r'\s*的成长密钥[^\n]*\n(.+)', 
                section, 
                re.DOTALL
            )
            soul_message = soul_match.group(1).strip() if soul_match else ""
            
            # 组合完整描述（用于个性建议栏）
            full_description = f"【{core_title}】\n\n"
            
            if cognitive_functions:
                full_description += "🧠 认知功能解析\n" + cognitive_functions + "\n\n"
            
            if talents_and_shadows:
                full_description += "💫 天赋与潜在阴影\n" + talents_and_shadows + "\n\n"
            
            if soul_message:
                full_description += "💎 成长密钥\n" + soul_message
            
            # 存储解析后的数据
            parsed_data = {
                "core": core_title,
                "cognitive_functions": cognitive_functions,
                "talents_and_shadows": talents_and_shadows,
                "soul_message": soul_message,
                "full_description": full_description.strip()
            }
            
            descriptions[personality_type] = parsed_data
        
        return descriptions
    
    @classmethod
    def get_descriptions(cls) -> Dict[str, Dict]:
        """
        获取所有MBTI性格类型的详细描述
        使用缓存机制避免重复解析
        """
        if cls._descriptions_cache is None:
            cls._descriptions_cache = cls._parse_mbti_file()
        return cls._descriptions_cache
    
    @classmethod
    def get_personality_description(cls, personality_type: str) -> Optional[Dict]:
        """
        获取特定性格类型的详细描述
        
        Args:
            personality_type: MBTI性格类型，如"INTJ"
        
        Returns:
            包含详细描述的字典，如果类型不存在则返回None
        """
        descriptions = cls.get_descriptions()
        return descriptions.get(personality_type.upper())
    
    @classmethod
    def clear_cache(cls):
        """清除缓存，用于重新加载文件"""
        cls._descriptions_cache = None
