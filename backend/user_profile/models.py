from django.db import models
from django.utils import timezone


class UserProfile(models.Model):
    PRICE_SENSITIVITY_CHOICES = [
        ('high', '价格敏感'),
        ('medium', '中等'),
        ('low', '价格不敏感'),
    ]

    user_id = models.CharField(max_length=100, unique=True, verbose_name="用户ID")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    price_sensitivity = models.CharField(
        max_length=10,
        choices=PRICE_SENSITIVITY_CHOICES,
        default='medium',
        verbose_name="价格敏感度"
    )

    preferences = models.JSONField(default=list, verbose_name="偏好标签")
    categories = models.JSONField(default=list, verbose_name="常买品类")
    scenes = models.JSONField(default=list, verbose_name="场景偏好")

    total_searches = models.IntegerField(default=0, verbose_name="总搜索次数")
    total_clicks = models.IntegerField(default=0, verbose_name="总点击次数")
    total_purchases = models.IntegerField(default=0, verbose_name="总购买次数")

    class Meta:
        db_table = 'user_profile'
        verbose_name = '用户画像'
        verbose_name_plural = '用户画像'

    def __str__(self):
        return f"UserProfile({self.user_id})"

    def update_preference(self, tag: str, weight: int = 1):
        if not isinstance(self.preferences, list):
            self.preferences = []
        if tag not in self.preferences:
            self.preferences.append(tag)
        self.save()

    def add_behavior(self, behavior_type: str):
        if behavior_type == 'search':
            self.total_searches += 1
        elif behavior_type == 'click':
            self.total_clicks += 1
        elif behavior_type == 'purchase':
            self.total_purchases += 1
        self.save()

    def get_profile_summary(self) -> dict:
        return {
            "user_id": self.user_id,
            "price_sensitivity": self.price_sensitivity,
            "preferences": self.preferences,
            "categories": self.categories,
            "scenes": self.scenes,
            "total_searches": self.total_searches,
            "total_clicks": self.total_clicks,
            "total_purchases": self.total_purchases,
        }


class UserBehavior(models.Model):
    BEHAVIOR_TYPE_CHOICES = [
        ('search', '搜索'),
        ('click', '点击'),
        ('view', '浏览'),
        ('collect', '收藏'),
        ('purchase', '购买'),
        ('compare', '比价'),
    ]

    user_id = models.CharField(max_length=100, verbose_name="用户ID")
    behavior_type = models.CharField(max_length=20, choices=BEHAVIOR_TYPE_CHOICES, verbose_name="行为类型")
    product_id = models.IntegerField(null=True, blank=True, verbose_name="商品ID")
    search_keyword = models.CharField(max_length=200, null=True, blank=True, verbose_name="搜索关键词")
    intent_tags = models.JSONField(default=dict, verbose_name="意图标签")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="行为时间")

    class Meta:
        db_table = 'user_behavior'
        verbose_name = '用户行为记录'
        verbose_name_plural = '用户行为记录'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user_id}-{self.behavior_type}-{self.created_at}"


class UserDialogueHistory(models.Model):
    user_id = models.CharField(max_length=100, verbose_name="用户ID")
    user_input = models.TextField(verbose_name="用户输入")
    system_response = models.TextField(verbose_name="系统回复")
    intent_tags = models.JSONField(default=dict, verbose_name="意图标签")
    recommendations = models.JSONField(default=list, verbose_name="推荐结果")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="对话时间")

    class Meta:
        db_table = 'user_dialogue_history'
        verbose_name = '对话历史'
        verbose_name_plural = '对话历史'
        ordering = ['-created_at']

    def __str__(self):
        return f"Dialogue({self.user_id}, {self.created_at})"
