"""
语音日程管理器
Voice Schedule Manager
"""

import json
import base64
from datetime import datetime
from typing import Dict, Any, Optional, List
from ..ai.nlp_engine import nlp_engine
from ..ai.context_manager import context_manager
from ..services.schedule_service import ScheduleService


class VoiceScheduleManager:
    """语音日程管理器"""
    
    def __init__(self):
        # 语音识别配置
        self.speech_config = {
            'language': 'zh-CN',
            'sample_rate': 16000,
            'channels': 1,
            'format': 'wav',
            'encoding': 'linear16'
        }
        
        # 语音合成配置
        self.tts_config = {
            'voice': 'zh-CN-XiaoxiaoNeural',
            'rate': 'medium',
            'pitch': 'medium',
            'volume': 1.0
        }
        
        # 意图识别关键词
        self.intent_keywords = {
            'create': ['创建', '安排', '添加', '新建', '设立'],
            'query': ['查询', '查看', '找', '搜索', '显示'],
            'update': ['修改', '更改', '调整', '改到', '更新'],
            'delete': ['删除', '取消', '去掉', '移除'],
            'remind': ['提醒', '通知', '设置提醒'],
            'today': ['今天', '今日', '本日'],
            'tomorrow': ['明天', '明日'],
            'week': ['本周', '这周', '本周'],
            'urgent': ['紧急', '急', '重要', '关键']
        }
        
        # 情感检测关键词
        self.emotion_keywords = {
            'stressed': ['太忙了', '很累', '压力', '紧张', '焦虑'],
            'relaxed': ['轻松', '不急', '慢慢来', '还好'],
            'excited': ['期待', '很棒', '太好了', '兴奋'],
            'worried': ['担心', '害怕', '紧张', '不安']
        }
    
    def process_voice_command(
        self, 
        audio_data: bytes,
        session_id: str = 'default'
    ) -> Dict[str, Any]:
        """
        处理语音命令
        
        Args:
            audio_data: 音频数据（base64编码或二进制）
            session_id: 会话ID
            
        Returns:
            处理结果和语音响应
        """
        try:
            # 步骤1: 语音识别
            recognition_result = self._speech_to_text(audio_data)
            if not recognition_result['success']:
                return self._generate_error_response("语音识别失败", recognition_result['error'])
            
            text = recognition_result['text']
            
            # 步骤2: 情感检测
            emotion = self._detect_emotion(text)
            
            # 步骤3: 意图识别
            intent = self._recognize_intent(text)
            
            # 步骤4: 执行相应操作
            execution_result = self._execute_voice_command(text, intent, session_id)
            
            # 步骤5: 生成语音响应
            voice_response = self._generate_voice_response(
                execution_result, 
                intent, 
                emotion
            )
            
            return {
                "success": True,
                "voice_command": {
                    "recognized_text": text,
                    "detected_intent": intent,
                    "detected_emotion": emotion,
                    "confidence": recognition_result.get('confidence', 0.0)
                },
                "execution_result": execution_result,
                "voice_response": voice_response,
                "session_id": session_id
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"语音命令处理失败: {str(e)}",
                "error_type": "processing_error"
            }
    
    def _speech_to_text(self, audio_data: bytes) -> Dict[str, Any]:
        """
        语音识别（语音转文本）
        
        Args:
            audio_data: 音频数据
            
        Returns:
            识别结果
        """
        try:
            # 模拟语音识别（实际项目中可以使用SpeechRecognition库或云服务）
            # 这里返回一个模拟结果
            
            # 检查音频数据长度来模拟不同的识别结果
            audio_length = len(audio_data)
            
            if audio_length < 1000:
                # 太短，可能是噪音
                return {
                    "success": False,
                    "error": "音频太短，无法识别",
                    "confidence": 0.0
                }
            
            # 模拟不同的语音命令
            sample_commands = [
                "明天上午10点开会",
                "查询今天的日程",
                "把那个会议改到下午3点",
                "创建一个明天晚上的约会",
                "删除今天的第一个日程"
            ]
            
            # 简单的模拟：根据音频长度选择不同的命令
            command_index = min(audio_length // 5000, len(sample_commands) - 1)
            recognized_text = sample_commands[command_index]
            
            return {
                "success": True,
                "text": recognized_text,
                "confidence": 0.85 + (audio_length % 10) / 100  # 模拟置信度
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "confidence": 0.0
            }
    
    def _detect_emotion(self, text: str) -> Dict[str, Any]:
        """
        情感检测
        
        Args:
            text: 识别的文本
            
        Returns:
            情感检测结果
        """
        emotion_scores = {}
        detected_emotion = 'neutral'
        confidence = 0.0
        
        # 计算各种情感的分数
        for emotion, keywords in self.emotion_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in text:
                    score += 1
            emotion_scores[emotion] = score
        
        # 找出最高分数的情感
        if emotion_scores:
            max_emotion = max(emotion_scores, key=emotion_scores.get)
            max_score = emotion_scores[max_emotion]
            
            if max_score > 0:
                detected_emotion = max_emotion
                confidence = min(max_score / len(keywords), 1.0)
        
        return {
            "emotion": detected_emotion,
            "confidence": confidence,
            "scores": emotion_scores
        }
    
    def _recognize_intent(self, text: str) -> Dict[str, Any]:
        """
        意图识别
        
        Args:
            text: 识别的文本
            
        Returns:
            意图识别结果
        """
        intent_scores = {}
        detected_intent = 'unknown'
        confidence = 0.0
        
        # 计算各种意图的分数
        for intent, keywords in self.intent_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in text:
                    score += 1
            intent_scores[intent] = score
        
        # 找出最高分数的意图
        if intent_scores:
            max_intent = max(intent_scores, key=intent_scores.get)
            max_score = intent_scores[max_intent]
            
            if max_score > 0:
                detected_intent = max_intent
                confidence = min(max_score / len(keywords), 1.0)
        
        return {
            "intent": detected_intent,
            "confidence": confidence,
            "scores": intent_scores
        }
    
    def _execute_voice_command(
        self, 
        text: str, 
        intent: Dict[str, Any], 
        session_id: str
    ) -> Dict[str, Any]:
        """
        执行语音命令
        
        Args:
            text: 命令文本
            intent: 意图识别结果
            session_id: 会话ID
            
        Returns:
            执行结果
        """
        intent_type = intent.get('intent', 'unknown')
        
        try:
            if intent_type == 'create':
                return self._handle_create_schedule(text, session_id)
            elif intent_type == 'query':
                return self._handle_query_schedule(text, session_id)
            elif intent_type == 'update':
                return self._handle_update_schedule(text, session_id)
            elif intent_type == 'delete':
                return self._handle_delete_schedule(text, session_id)
            elif intent_type == 'remind':
                return self._handle_set_reminder(text, session_id)
            else:
                return {
                    "success": False,
                    "message": "无法理解您的意图，请重新表述",
                    "suggestion": "您可以说：创建日程、查询日程、修改日程等"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"执行命令失败: {str(e)}",
                "intent": intent_type
            }
    
    def _handle_create_schedule(self, text: str, session_id: str) -> Dict[str, Any]:
        """处理创建日程命令"""
        # 使用自然语言创建日程
        from ..ai.nlp_engine import nlp_engine
        
        parsed = nlp_engine.parse_schedule_request(text)
        
        if parsed.get('confidence', 0) < 0.3:
            return {
                "success": False,
                "message": "无法理解日程创建指令，请提供更具体的时间和信息"
            }
        
        # 构建日程数据
        from src.schemas import ScheduleCreate, SchedulePriority, ScheduleCategory
        
        schedule_data = ScheduleCreate(
            title=parsed.get('title', '语音创建的日程'),
            description=parsed.get('description', text),
            start_time=parsed['start_time'],
            end_time=parsed['end_time'],
            priority=SchedulePriority('2'),  # 默认普通优先级
            category=ScheduleCategory(parsed.get('category', 'personal'))
        )
        
        # 创建日程
        result = ScheduleService.create_schedule(schedule_data)
        
        if result.get('success'):
            # 更新上下文
            context_manager.update_context(
                session_id,
                'schedule_mentioned',
                result['schedule']
            )
            
            return {
                "success": True,
                "message": f"已为您创建日程：{result['schedule']['title']}",
                "schedule": result['schedule'],
                "action": "schedule_created"
            }
        else:
            return result
    
    def _handle_query_schedule(self, text: str, session_id: str) -> Dict[str, Any]:
        """处理查询日程命令"""
        # 使用自然语言查询
        from ..ai.query_engine import query_engine
        
        query_result = query_engine.parse_natural_query(text)
        
        if query_result['confidence'] < 0.3:
            return {
                "success": False,
                "message": "无法理解查询指令，请提供更具体的查询条件"
            }
        
        # 构建查询参数
        from src.schemas import ScheduleQuery
        
        query_kwargs = {
            "limit": 20,
            "offset": 0,
            "sort_by": "start_time",
            "sort_order": "asc"
        }
        
        # 映射查询参数
        for key, value in query_result['query_params'].items():
            if key in ['category', 'status', 'keyword', 'priority']:
                query_kwargs[key] = value
        
        query_params = ScheduleQuery(**query_kwargs)
        
        # 执行查询
        schedules_result = ScheduleService.get_schedules(query_params)
        
        if schedules_result.get('success'):
            schedules = schedules_result.get('schedules', [])
            
            return {
                "success": True,
                "message": f"找到 {len(schedules)} 个相关日程",
                "schedules": schedules[:5],  # 语音反馈最多5个
                "action": "schedule_queried",
                "total_count": len(schedules)
            }
        else:
            return schedules_result
    
    def _handle_update_schedule(self, text: str, session_id: str) -> Dict[str, Any]:
        """处理更新日程命令"""
        # 使用上下文感知更新
        update_intent = context_manager.extract_update_intent(text, session_id)
        
        if not update_intent.get('intent_type'):
            return {
                "success": False,
                "message": "无法理解更新指令，请说明要更新哪个日程以及如何更新"
            }
        
        # 这里可以复用contextual_update_schedule的逻辑
        # 为了简化，返回一个模拟结果
        return {
            "success": True,
            "message": "日程更新指令已识别，正在处理中",
            "update_intent": update_intent,
            "action": "schedule_updated"
        }
    
    def _handle_delete_schedule(self, text: str, session_id: str) -> Dict[str, Any]:
        """处理删除日程命令"""
        return {
            "success": True,
            "message": "删除指令已收到，请在界面上确认删除操作",
            "action": "schedule_deleted",
            "requires_confirmation": True
        }
    
    def _handle_set_reminder(self, text: str, session_id: str) -> Dict[str, Any]:
        """处理设置提醒命令"""
        return {
            "success": True,
            "message": "提醒设置指令已收到，正在为您设置智能提醒",
            "action": "reminder_set"
        }
    
    def _generate_voice_response(
        self, 
        execution_result: Dict[str, Any], 
        intent: Dict[str, Any], 
        emotion: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        生成语音响应
        
        Args:
            execution_result: 执行结果
            intent: 意图信息
            emotion: 情感信息
            
        Returns:
            语音响应
        """
        # 生成响应文本
        response_text = self._generate_response_text(execution_result, intent, emotion)
        
        # 语音合成（模拟）
        audio_data = self._text_to_speech(response_text)
        
        return {
            "text": response_text,
            "audio_data": audio_data,
            "voice_settings": self.tts_config,
            "emotion_adapted": emotion.get('emotion', 'neutral') != 'neutral'
        }
    
    def _generate_response_text(
        self, 
        execution_result: Dict[str, Any], 
        intent: Dict[str, Any], 
        emotion: Dict[str, Any]
    ) -> str:
        """生成响应文本"""
        if not execution_result.get('success'):
            return f"抱歉，{execution_result.get('message', '处理失败')}"
        
        intent_type = intent.get('intent', 'unknown')
        emotion_type = emotion.get('emotion', 'neutral')
        
        # 基于意图和情感生成响应
        if intent_type == 'create':
            base_response = execution_result.get('message', '日程已创建')
            if emotion_type == 'excited':
                base_response += "太棒了！"
            elif emotion_type == 'stressed':
                base_response += "希望能帮到您。"
                
        elif intent_type == 'query':
            count = execution_result.get('total_count', 0)
            if count == 0:
                base_response = "没有找到相关日程。"
            elif count <= 5:
                base_response = f"为您找到了{count}个日程。"
            else:
                base_response = f"找到了较多日程，具体信息请查看界面。"
                
        elif intent_type == 'update':
            base_response = execution_result.get('message', '日程已更新')
            
        elif intent_type == 'delete':
            if execution_result.get('requires_confirmation'):
                base_response = "删除日程需要确认，请在界面上完成确认。"
            else:
                base_response = "日程已删除。"
                
        else:
            base_response = "指令已执行。"
        
        # 添加情感化的结尾
        if emotion_type == 'stressed':
            base_response += "别太担心，一切都会顺利的。"
        elif emotion_type == 'excited':
            base_response += "继续保持好心情！"
        elif emotion_type == 'relaxed':
            base_response += "有什么需要随时告诉我。"
        
        return base_response
    
    def _text_to_speech(self, text: str) -> Dict[str, Any]:
        """
        文本转语音（模拟）
        
        Args:
            text: 要转换的文本
            
        Returns:
            语音数据
        """
        try:
            # 模拟语音合成
            # 实际项目中可以使用pyttsx3、gTTS或云服务
            
            # 生成模拟音频数据
            text_length = len(text)
            audio_size = text_length * 100  # 模拟音频大小
            
            # 创建模拟的音频数据
            mock_audio_data = b'MOCK_AUDIO_DATA_' + str(audio_size).encode() + b'_' + text.encode('utf-8')
            
            return {
                "success": True,
                "audio_data": base64.b64encode(mock_audio_data).decode('utf-8'),
                "format": self.speech_config['format'],
                "sample_rate": self.speech_config['sample_rate'],
                "duration_estimate": text_length * 0.1  # 估计播放时长
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "audio_data": None
            }
    
    def _generate_error_response(self, error_message: str, error_detail: str = None) -> Dict[str, Any]:
        """生成错误响应"""
        error_text = f"抱歉，{error_message}。"
        if error_detail:
            error_text += f"错误详情：{error_detail}"
        
        # 生成错误语音响应
        voice_response = {
            "text": error_text,
            "audio_data": self._text_to_speech(error_text),
            "is_error": True
        }
        
        return {
            "success": False,
            "message": error_message,
            "error_detail": error_detail,
            "voice_response": voice_response
        }
    
    def get_voice_settings(self) -> Dict[str, Any]:
        """获取语音设置"""
        return {
            "speech_recognition": self.speech_config,
            "text_to_speech": self.tts_config,
            "supported_languages": ["zh-CN", "en-US"],
            "supported_formats": ["wav", "mp3", "ogg"],
            "features": {
                "emotion_detection": True,
                "intent_recognition": True,
                "context_awareness": True,
                "natural_language_processing": True
            }
        }
    
    def update_voice_settings(self, new_settings: Dict[str, Any]) -> Dict[str, Any]:
        """更新语音设置"""
        try:
            if 'speech_recognition' in new_settings:
                self.speech_config.update(new_settings['speech_recognition'])
            
            if 'text_to_speech' in new_settings:
                self.tts_config.update(new_settings['text_to_speech'])
            
            return {
                "success": True,
                "message": "语音设置已更新",
                "current_settings": self.get_voice_settings()
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"更新语音设置失败: {str(e)}"
            }


# 全局语音管理器实例
voice_schedule_manager = VoiceScheduleManager()