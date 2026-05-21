from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name="商品名称")
    category = models.CharField(max_length=50, verbose_name="商品品类")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="价格")
    original_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="原价")

    sales = models.IntegerField(default=0, verbose_name="销量")
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=5.0, verbose_name="评分")

    tags = models.JSONField(default=list, verbose_name="标签")
    description = models.TextField(blank=True, verbose_name="商品描述")

    image_url = models.CharField(max_length=500, blank=True, verbose_name="图片URL")
    detail_url = models.CharField(max_length=500, blank=True, verbose_name="详情页URL")

    stock = models.IntegerField(default=100, verbose_name="库存")
    brand = models.CharField(max_length=100, blank=True, verbose_name="品牌")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        db_table = 'product'
        verbose_name = '商品'
        verbose_name_plural = '商品'
        ordering = ['-sales']

    def __str__(self):
        return self.name

    def get_discount(self):
        if self.original_price and self.original_price > 0:
            return round((1 - self.price / self.original_price) * 100, 1)
        return 0


class ProductComment(models.Model):
    COMMENT_TYPE_CHOICES = [
        ('positive', '好评'),
        ('neutral', '中评'),
        ('negative', '差评'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='comments', verbose_name="商品")
    user_name = models.CharField(max_length=100, verbose_name="用户名")
    comment_type = models.CharField(max_length=10, choices=COMMENT_TYPE_CHOICES, verbose_name="评论类型")

    content = models.TextField(verbose_name="评论内容")
    rating = models.IntegerField(default=5, verbose_name="评分")

    is_verified = models.BooleanField(default=False, verbose_name="是否已验证购买")
    is_real = models.BooleanField(default=True, verbose_name="是否真实评论")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="评论时间")

    class Meta:
        db_table = 'product_comment'
        verbose_name = '商品评论'
        verbose_name_plural = '商品评论'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.product.name} - {self.user_name}"


class Category(models.Model):
    name = models.CharField(max_length=50, verbose_name="品类名称")
    keywords = models.JSONField(default=list, verbose_name="关联关键词")
    icon = models.CharField(max_length=50, blank=True, verbose_name="图标")

    class Meta:
        db_table = 'category'
        verbose_name = '商品品类'
        verbose_name_plural = '商品品类'

    def __str__(self):
        return self.name
