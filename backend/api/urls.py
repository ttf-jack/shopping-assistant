from django.urls import path
from . import views

urlpatterns = [
    path('chat/', views.chat_view, name='chat'),
    path('welcome/', views.welcome_view, name='welcome'),
    path('products/', views.products_view, name='products'),
    path('compare/', views.compare_view, name='compare'),
    path('feedback/', views.feedback_view, name='feedback'),
    path('profile/', views.profile_view, name='profile'),
    path('dialogue-history/', views.dialogue_history_view, name='dialogue_history'),
]
