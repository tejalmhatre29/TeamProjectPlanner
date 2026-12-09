
import json
import inspect

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from implementation.user import UserImplementation
from implementation.team import TeamImplementation
from implementation.project_board import ProjectBoardImplementation


user_api = UserImplementation()
team_api = TeamImplementation()
board_api = ProjectBoardImplementation()


API_MODULES = {
    "users": user_api,
    "teams": team_api,
    "boards": board_api,
}


@csrf_exempt
def api_handler(request, module, action):

    if request.method != "POST":
        return JsonResponse(
            {"error": "Only POST requests are allowed"},
            status=405
        )

    api_instance = API_MODULES.get(module)

    if api_instance is None:
        return JsonResponse(
            {"error": "Invalid API module"},
            status=404
        )

    if action.startswith("_"):
        return JsonResponse(
            {"error": "Invalid API action"},
            status=404
        )

    method = getattr(api_instance, action, None)

    if method is None or not callable(method):
        return JsonResponse(
            {"error": "Invalid API action"},
            status=404
        )

    try:
        parameters = inspect.signature(method).parameters

        if len(parameters) == 0:
            result = method()
        else:
            request_data = request.body.decode("utf-8")
            result = method(request_data)

        return JsonResponse(json.loads(result), safe=False)

    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=400)

    except (TypeError, json.JSONDecodeError):
        return JsonResponse(
            {"error": "Invalid request or response format"},
            status=400
        )
