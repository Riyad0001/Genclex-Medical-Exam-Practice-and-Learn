from rest_framework import serializers
from .models import CalculatorHistory



#--------------------------------- Calculative Serializer ----------------------------------- #
class CalculatorSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["calculate", "clear"])
    num1 = serializers.IntegerField(required=False)
    num2 = serializers.IntegerField(required=False)
    operation = serializers.ChoiceField(
        choices=["add", "sub", "mul", "div"],
        required=False
    )

class CalculatorHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = CalculatorHistory
        fields = '__all__'





