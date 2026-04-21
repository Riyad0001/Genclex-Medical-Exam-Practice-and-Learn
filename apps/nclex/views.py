from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from apps.nclex.models import CalculatorHistory
from .serializers import CalculatorSerializer, CalculatorHistory
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
# ------------------------------- Calculative APIVIEW -----------------------------------#
class CalculatorAPIView(APIView):
    # permission_classes= IsAuthenticated
    def post(self, request):
        serializer = CalculatorSerializer(data=request.data)

        if not serializer.is_valid():
            return Response({
                "status": "failed",
                "status_code": status.HTTP_400_BAD_REQUEST,
                "message": "Invalid data",
                "errors": serializer.errors
            })

        action = serializer.validated_data.get("action")

        if action == "clear":
            return Response({
                "status": "success",
                "status_code": status.HTTP_200_OK,
                "message": "Calculator cleared",
                "data": {
                    "num1": None,
                    "num2": None,
                    "operation": None,
                    "result": None
                }
            })

        num1 = serializer.validated_data.get("num1")
        num2 = serializer.validated_data.get("num2")
        operation = serializer.validated_data.get("operation")

        if num1 is None or num2 is None or operation is None:
            return Response({
                "status": "failed",
                "status_code": status.HTTP_400_BAD_REQUEST,
                "message": "num1, num2, operation required"
            })

        if operation == "add":
            result = num1 + num2
            expression = f"{int(num1)} + {int(num2)}"

        elif operation == "sub":
            result = num1 - num2
            expression = f"{num1} - {num2}"

        elif operation == "mul":
            result = num1 * num2
            expression = f"{num1} * {num2}"

        elif operation == "div":
            if num2 == 0:
                return Response({
                    "status": "failed",
                    "status_code": status.HTTP_400_BAD_REQUEST,
                    "message": "Cannot divide by zero"
                })
            result = num1 // num2
            expression = f"{int(num1)} / {int(num2)}"

        # save history
        history = CalculatorHistory.objects.create(
            user=request.user if request.user.is_authenticated else None,
            num1=num1,
            num2=num2,
            operation=operation,
            expression=expression,
            result=result
        )

        return Response({
            "status": "success",
            "status_code": status.HTTP_200_OK,
            "message": "Calculation successful",
            "data": {
                "num1": num1,
                "num2": num2,
                "operation": operation,
                "expression": expression,
                "result": result
            }

        })



    
 
