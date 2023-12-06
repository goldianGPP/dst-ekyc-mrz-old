from rest_framework import generics
from rest_framework import status
from rest_framework.response import Response
from .services.ocr_service import OcrService
from main.exceptions import BusinessException

class OcrMrzView(generics.CreateAPIView):
    def post(self, request, *args, **kwargs):
        try:
            request_body = request.data
            ocr_service = OcrService(request_body.get("image1"))
            result = ocr_service.perform_ocr_mrz(request_body.get("language"))

            if result:
                response = {"data": result, "message": "success", "status": status.HTTP_200_OK}
                return Response(response, status=status.HTTP_200_OK)
            else:
                return Response({"error": "failed"}, status=status.HTTP_400_BAD_REQUEST)
        except BusinessException as e:
            response = {"message": e.message, "code": e.code, "params": e.params, "status": e.status_code}
            return Response(response, status=e.status_code)
        except Exception as e:
            return Response({"error": "internal server error", "status" : status.HTTP_400_BAD_REQUEST}, status=status.HTTP_400_BAD_REQUEST)