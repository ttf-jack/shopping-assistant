from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json
from agents.coordinator import AgentCoordinator

coordinator = AgentCoordinator()


@csrf_exempt
@require_http_methods(["POST"])
def chat_view(request):
    try:
        data = json.loads(request.body)
        user_input = data.get("user_input", "")
        user_id = data.get("user_id", "anonymous")
        feedback = data.get("feedback", "")
        context = data.get("context", {})

        result = coordinator.get_recommendations_with_dialogue(
            user_input=user_input,
            user_profile=context.get("user_profile"),
            feedback=feedback
        )

        return JsonResponse({
            "code": 200,
            "message": "success",
            "data": result
        })
    except Exception as e:
        return JsonResponse({
            "code": 500,
            "message": str(e),
            "data": None
        })


@require_http_methods(["GET"])
def welcome_view(request):
    message = coordinator.get_welcome_message()
    return JsonResponse({
        "code": 200,
        "message": "success",
        "data": {
            "welcome_message": message
        }
    })


@require_http_methods(["GET"])
def products_view(request):
    products = coordinator.get_all_products()
    return JsonResponse({
        "code": 200,
        "message": "success",
        "data": {
            "products": products,
            "total": len(products)
        }
    })


@csrf_exempt
@require_http_methods(["POST"])
def compare_view(request):
    try:
        data = json.loads(request.body)
        product1_id = data.get("product1_id")
        product2_id = data.get("product2_id")

        products = coordinator.get_all_products()
        product1 = next((p for p in products if p["id"] == product1_id), None)
        product2 = next((p for p in products if p["id"] == product2_id), None)

        if not product1 or not product2:
            return JsonResponse({
                "code": 400,
                "message": "商品不存在",
                "data": None
            })

        dialogue_agent = coordinator.dialogue_agent
        comparison_text = dialogue_agent.generate_comparison_text(product1, product2)

        return JsonResponse({
            "code": 200,
            "message": "success",
            "data": {
                "product1": product1,
                "product2": product2,
                "comparison_text": comparison_text
            }
        })
    except Exception as e:
        return JsonResponse({
            "code": 500,
            "message": str(e),
            "data": None
        })


@csrf_exempt
@require_http_methods(["POST"])
def feedback_view(request):
    try:
        data = json.loads(request.body)
        user_id = data.get("user_id", "anonymous")
        feedback_type = data.get("feedback_type", "")
        product_id = data.get("product_id")

        return JsonResponse({
            "code": 200,
            "message": "success",
            "data": {
                "recorded": True,
                "feedback_type": feedback_type,
                "product_id": product_id
            }
        })
    except Exception as e:
        return JsonResponse({
            "code": 500,
            "message": str(e),
            "data": None
        })


@csrf_exempt
@require_http_methods(["GET", "POST"])
def profile_view(request):
    if request.method == "GET":
        user_id = request.GET.get("user_id", "anonymous")
        default_profile = {
            "user_id": user_id,
            "price_sensitivity": "medium",
            "preferences": [],
            "categories": [],
            "scenes": [],
            "total_searches": 0,
            "total_clicks": 0,
            "total_purchases": 0,
        }
        return JsonResponse({
            "code": 200,
            "message": "success",
            "data": default_profile
        })
    else:
        try:
            data = json.loads(request.body)
            profile = data.get("profile", {})
            return JsonResponse({
                "code": 200,
                "message": "success",
                "data": {
                    "updated": True,
                    "profile": profile
                }
            })
        except Exception as e:
            return JsonResponse({
                "code": 500,
                "message": str(e),
                "data": None
            })


@csrf_exempt
@require_http_methods(["GET"])
def dialogue_history_view(request):
    user_id = request.GET.get("user_id", "anonymous")
    mock_history = [
        {
            "id": 1,
            "user_input": "帮我推荐一个送妈妈的生日礼物",
            "system_response": "为你精选了以下好物，快来看看吧！🎁",
            "created_at": "2024-01-15 10:30:00"
        },
        {
            "id": 2,
            "user_input": "预算200元左右",
            "system_response": "好的，为你筛选200元左右的商品~",
            "created_at": "2024-01-15 10:31:00"
        }
    ]
    return JsonResponse({
        "code": 200,
        "message": "success",
        "data": {
            "history": mock_history,
            "total": len(mock_history)
        }
    })
