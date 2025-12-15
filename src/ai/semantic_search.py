"""
AI语义搜索引擎
AI Semantic Search Engine
"""

import re
import math
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from ..database import ScheduleOperations
from ..services.schedule_service import ScheduleService


class SemanticSearchEngine:
    """AI语义搜索引擎"""
    
    def __init__(self):
        # 语义相似度权重配置
        self.similarity_weights = {
            'title_match': 0.3,      # 标题匹配权重
            'description_match': 0.25, # 描述匹配权重
            'category_match': 0.15,    # 分类匹配权重
            'location_match': 0.15,    # 地点匹配权重
            'tag_match': 0.1,          # 标签匹配权重
            'time_relevance': 0.05     # 时间相关性权重
        }
        
        # 同义词词典
        self.synonym_dict = {
            # 工作相关
            '会议': ['会议', '开会', '讨论', '商议', '会谈', '洽谈'],
            '项目': ['项目', '工程', '计划', '方案', '任务'],
            '培训': ['培训', '学习', '学习班', '课程', '训练'],
            '汇报': ['汇报', '报告', '总结', '述职', '工作汇报'],
            
            # 娱乐相关
            '聚餐': ['聚餐', '吃饭', '用餐', '晚餐', '午餐', '会餐'],
            '约会': ['约会', '见面', '会面', '相见', '碰面'],
            '运动': ['运动', '健身', '锻炼', '体育', '活动'],
            '电影': ['电影', '观影', '看电影', '影片'],
            
            # 地点相关
            '公司': ['公司', '单位', '办公室', '公司办公室'],
            '会议室': ['会议室', '会议厅', '讨论室'],
            '餐厅': ['餐厅', '饭店', '餐馆', '食堂'],
            '家': ['家', '家里', '家中', '住宅'],
            
            # 时间相关
            '上午': ['上午', '早上', '早晨', '晨间'],
            '下午': ['下午', '午后', '中午后'],
            '晚上': ['晚上', '夜间', '晚间', '夜'],
            '周末': ['周末', '星期天', '周日', '双休日']
        }
        
        # 主题关键词映射
        self.topic_keywords = {
            '工作': ['工作', '会议', '项目', '任务', '汇报', '业务', '客户'],
            '学习': ['学习', '培训', '课程', '考试', '作业', '读书', '研究'],
            '健康': ['运动', '健身', '锻炼', '体检', '医疗', '健康', '体育'],
            '娱乐': ['娱乐', '电影', '聚餐', '约会', '购物', '旅游', '休闲'],
            '生活': ['生活', '家庭', '家务', '购物', '超市', '维修', '办事'],
            '社交': ['社交', '朋友', '聚会', '派对', '活动', '见面']
        }
    
    def semantic_search(
        self, 
        query: str, 
        similarity_threshold: float = 0.7,
        limit: int = 50,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        执行语义搜索
        
        Args:
            query: 语义搜索查询
            similarity_threshold: 相似度阈值
            limit: 返回结果数量限制
            filters: 额外过滤条件
            
        Returns:
            搜索结果
        """
        try:
            # 预处理查询
            processed_query = self._preprocess_query(query)
            
            # 获取所有候选日程
            candidate_schedules = self._get_candidate_schedules(filters, limit * 3)  # 获取更多候选用于筛选
            
            if not candidate_schedules:
                return {
                    "success": True,
                    "message": "没有找到相关的日程",
                    "results": [],
                    "total_count": 0,
                    "query_analysis": {
                        "original_query": query,
                        "processed_query": processed_query,
                        "detected_topics": []
                    }
                }
            
            # 计算相似度分数
            scored_results = []
            for schedule in candidate_schedules:
                similarity_score = self._calculate_semantic_similarity(processed_query, schedule)
                
                if similarity_score >= similarity_threshold:
                    scored_results.append({
                        'schedule': schedule,
                        'similarity_score': similarity_score,
                        'match_details': self._get_match_details(processed_query, schedule)
                    })
            
            # 按相似度排序
            scored_results.sort(key=lambda x: x['similarity_score'], reverse=True)
            
            # 限制返回数量
            results = scored_results[:limit]
            
            # 分析查询意图和主题
            query_analysis = self._analyze_query(processed_query)
            
            return {
                "success": True,
                "message": f"找到 {len(results)} 个相关日程",
                "results": results,
                "total_count": len(results),
                "query_analysis": query_analysis,
                "search_metadata": {
                    "similarity_threshold": similarity_threshold,
                    "candidate_count": len(candidate_schedules),
                    "search_time": datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"语义搜索失败: {str(e)}",
                "results": [],
                "total_count": 0
            }
    
    def _preprocess_query(self, query: str) -> Dict[str, Any]:
        """预处理查询"""
        processed = {
            'original': query,
            'cleaned': query.strip(),
            'tokens': self._tokenize(query),
            'keywords': self._extract_keywords(query),
            'entities': self._extract_entities(query),
            'topics': self._detect_topics(query),
            'synonyms': {}
        }
        
        # 扩展同义词
        for keyword in processed['keywords']:
            synonyms = self._get_synonyms(keyword)
            if synonyms:
                processed['synonyms'][keyword] = synonyms
        
        return processed
    
    def _tokenize(self, text: str) -> List[str]:
        """文本分词"""
        # 简单的中文分词（实际项目中可以使用jieba等专业分词工具）
        tokens = []
        words = re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z0-9]+', text)
        
        for word in words:
            if len(word) >= 2:  # 过滤单字
                tokens.append(word)
        
        return tokens
    
    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 移除停用词
        stop_words = {'的', '了', '和', '与', '跟', '在', '到', '去', '有', '什么', '安排', '日程', '是', '我', '你', '他', '她'}
        
        keywords = []
        tokens = self._tokenize(text)
        
        for token in tokens:
            if token not in stop_words and len(token) >= 2:
                keywords.append(token)
        
        return keywords
    
    def _extract_entities(self, text: str) -> Dict[str, List[str]]:
        """提取实体"""
        entities = {
            'time': [],
            'location': [],
            'person': [],
            'organization': []
        }
        
        # 时间实体
        time_patterns = [
            r'\d{1,2}点\d{0,2}',
            r'上午|下午|晚上|中午|凌晨',
            r'今天|明天|后天|昨天|前天',
            r'\d{1,2}月\d{1,2}日'
        ]
        
        for pattern in time_patterns:
            matches = re.findall(pattern, text)
            entities['time'].extend(matches)
        
        # 地点实体
        location_patterns = [
            r'[\u4e00-\u9fff]{2,8}(?:公司|单位|办公室|会议室|餐厅|商场|学校|医院)',
            r'[\u4e00-\u9fff]{2,8}(?:路|街|广场|中心|大厦|酒店)'
        ]
        
        for pattern in location_patterns:
            matches = re.findall(pattern, text)
            entities['location'].extend(matches)
        
        return entities
    
    def _detect_topics(self, text: str) -> List[str]:
        """检测主题"""
        detected_topics = []
        
        for topic, keywords in self.topic_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    if topic not in detected_topics:
                        detected_topics.append(topic)
                    break
        
        return detected_topics
    
    def _get_synonyms(self, word: str) -> List[str]:
        """获取同义词"""
        for main_word, synonyms in self.synonym_dict.items():
            if word in synonyms or word == main_word:
                return [s for s in synonyms if s != word]
        return []
    
    def _get_candidate_schedules(self, filters: Optional[Dict[str, Any]], limit: int) -> List[Dict[str, Any]]:
        """获取候选日程"""
        try:
            # 构建基础查询参数
            from src.schemas import ScheduleQuery, ScheduleStatus
            
            query_kwargs = {
                "limit": limit,
                "offset": 0,
                "sort_by": "start_time",
                "sort_order": "desc"  # 最新的在前
            }
            
            # 应用额外过滤条件
            if filters:
                for key, value in filters.items():
                    if key == 'category':
                        query_kwargs['category'] = value
                    elif key == 'status':
                        query_kwargs['status'] = ScheduleStatus(value) if value != 'all' else None
                    elif key == 'priority':
                        query_kwargs['priority'] = value
                    elif key == 'date_range' and isinstance(value, dict):
                        if 'start_date' in value:
                            query_kwargs['start_date'] = value['start_date']
                        if 'end_date' in value:
                            query_kwargs['end_date'] = value['end_date']
            
            query_params = ScheduleQuery(**query_kwargs)
            result = ScheduleService.get_schedules(query_params)
            
            if result.get('success'):
                return result.get('schedules', [])
            else:
                return []
                
        except Exception as e:
            print(f"获取候选日程失败: {str(e)}")
            return []
    
    def _calculate_semantic_similarity(self, query: Dict[str, Any], schedule: Dict[str, Any]) -> float:
        """计算语义相似度"""
        total_score = 0.0
        
        # 标题相似度
        title_score = self._calculate_text_similarity(query, schedule.get('title', ''))
        total_score += title_score * self.similarity_weights['title_match']
        
        # 描述相似度
        desc_score = self._calculate_text_similarity(query, schedule.get('description', ''))
        total_score += desc_score * self.similarity_weights['description_match']
        
        # 分类相似度
        category_score = self._calculate_category_similarity(query, schedule.get('category', ''))
        total_score += category_score * self.similarity_weights['category_match']
        
        # 地点相似度
        location_score = self._calculate_location_similarity(query, schedule.get('location_name', ''))
        total_score += location_score * self.similarity_weights['location_match']
        
        # 标签相似度
        tags = schedule.get('tags', [])
        if tags:
            tag_score = self._calculate_tag_similarity(query, tags)
            total_score += tag_score * self.similarity_weights['tag_match']
        
        # 时间相关性
        time_score = self._calculate_time_relevance(query, schedule.get('start_time', ''))
        total_score += time_score * self.similarity_weights['time_relevance']
        
        return min(total_score, 1.0)  # 确保分数不超过1.0
    
    def _calculate_text_similarity(self, query: Dict[str, Any], text: str) -> float:
        """计算文本相似度"""
        if not text:
            return 0.0
        
        text_keywords = self._extract_keywords(text)
        query_keywords = query['keywords']
        
        if not text_keywords or not query_keywords:
            return 0.0
        
        # 计算关键词匹配度
        matches = 0
        for q_keyword in query_keywords:
            # 直接匹配
            if q_keyword in text_keywords:
                matches += 1
            else:
                # 同义词匹配
                synonyms = query['synonyms'].get(q_keyword, [])
                if any(syn in text_keywords for syn in synonyms):
                    matches += 0.8  # 同义词匹配给予略低的权重
        
        # 计算Jaccard相似度
        intersection = len(set(query_keywords) & set(text_keywords))
        union = len(set(query_keywords) | set(text_keywords))
        
        jaccard_score = intersection / union if union > 0 else 0.0
        keyword_score = matches / len(query_keywords) if query_keywords else 0.0
        
        return max(jaccard_score, keyword_score)
    
    def _calculate_category_similarity(self, query: Dict[str, Any], category: str) -> float:
        """计算分类相似度"""
        if not category or not query['topics']:
            return 0.0
        
        query_topics = query['topics']
        
        # 分类到主题的映射
        category_to_topic = {
            'work': '工作',
            'meeting': '工作',
            'study': '学习',
            'health': '健康',
            'entertainment': '娱乐',
            'personal': '生活',
            'other': '生活'
        }
        
        topic = category_to_topic.get(category.lower(), '')
        
        if topic in query_topics:
            return 1.0
        else:
            return 0.0
    
    def _calculate_location_similarity(self, query: Dict[str, Any], location: str) -> float:
        """计算地点相似度"""
        if not location or not query['entities']['location']:
            return 0.0
        
        location_text = location.lower()
        query_locations = [loc.lower() for loc in query['entities']['location']]
        
        # 检查是否包含地点实体
        for query_loc in query_locations:
            if query_loc in location_text or location_text in query_loc:
                return 1.0
        
        return 0.0
    
    def _calculate_tag_similarity(self, query: Dict[str, Any], tags: List[str]) -> float:
        """计算标签相似度"""
        if not tags or not query['keywords']:
            return 0.0
        
        tag_texts = [tag.lower() for tag in tags]
        query_keywords = [kw.lower() for kw in query['keywords']]
        
        matches = len(set(query_keywords) & set(tag_texts))
        return matches / len(query_keywords) if query_keywords else 0.0
    
    def _calculate_time_relevance(self, query: Dict[str, Any], start_time: str) -> float:
        """计算时间相关性"""
        if not start_time or not query['entities']['time']:
            return 0.0
        
        try:
            schedule_time = datetime.fromisoformat(start_time)
            current_time = datetime.now()
            
            # 检查是否是最近的日程
            time_diff = abs((schedule_time - current_time).total_seconds())
            days_diff = time_diff / (24 * 3600)
            
            # 7天内的日程给予较高的相关性
            if days_diff <= 7:
                return 1.0 - (days_diff / 14)  # 线性衰减
            else:
                return 0.0
                
        except:
            return 0.0
    
    def _get_match_details(self, query: Dict[str, Any], schedule: Dict[str, Any]) -> Dict[str, Any]:
        """获取匹配详情"""
        details = {
            'title_match': False,
            'description_match': False,
            'category_match': False,
            'location_match': False,
            'tag_match': False,
            'time_relevance': False,
            'matched_keywords': [],
            'matched_synonyms': []
        }
        
        # 检查标题匹配
        title_similarity = self._calculate_text_similarity(query, schedule.get('title', ''))
        if title_similarity > 0.3:
            details['title_match'] = True
        
        # 检查描述匹配
        desc_similarity = self._calculate_text_similarity(query, schedule.get('description', ''))
        if desc_similarity > 0.3:
            details['description_match'] = True
        
        # 检查分类匹配
        category_similarity = self._calculate_category_similarity(query, schedule.get('category', ''))
        if category_similarity > 0:
            details['category_match'] = True
        
        # 检查地点匹配
        location_similarity = self._calculate_location_similarity(query, schedule.get('location_name', ''))
        if location_similarity > 0:
            details['location_match'] = True
        
        # 检查标签匹配
        tags = schedule.get('tags', [])
        if tags:
            tag_similarity = self._calculate_tag_similarity(query, tags)
            if tag_similarity > 0:
                details['tag_match'] = True
        
        # 检查时间相关性
        time_relevance = self._calculate_time_relevance(query, schedule.get('start_time', ''))
        if time_relevance > 0:
            details['time_relevance'] = True
        
        # 找出匹配的关键词
        title_text = schedule.get('title', '').lower()
        desc_text = schedule.get('description', '').lower()
        tag_texts = [tag.lower() for tag in tags]
        
        for keyword in query['keywords']:
            keyword_lower = keyword.lower()
            
            if keyword_lower in title_text or keyword_lower in desc_text:
                details['matched_keywords'].append(keyword)
            
            # 检查同义词匹配
            synonyms = query['synonyms'].get(keyword, [])
            for synonym in synonyms:
                if synonym in title_text or synonym in desc_text or synonym in tag_texts:
                    details['matched_synonyms'].append(f"{keyword}->{synonym}")
        
        return details
    
    def _analyze_query(self, processed_query: Dict[str, Any]) -> Dict[str, Any]:
        """分析查询"""
        return {
            'original_query': processed_query['original'],
            'processed_query': processed_query['cleaned'],
            'detected_topics': processed_query['topics'],
            'extracted_keywords': processed_query['keywords'],
            'extracted_entities': processed_query['entities'],
            'synonym_expansions': processed_query['synonyms'],
            'query_complexity': {
                'keyword_count': len(processed_query['keywords']),
                'entity_count': sum(len(entities) for entities in processed_query['entities'].values()),
                'topic_count': len(processed_query['topics'])
            }
        }


# 全局语义搜索引擎实例
semantic_search_engine = SemanticSearchEngine()