from django.contrib import admin
from apps.nclex.models import CalculatorHistory


@admin.register(CalculatorHistory)
class CalculatorHistoryAdmin(admin.ModelAdmin):
    list_display = ('num1', 'num2', 'operation', 'expression', 'result', 'created_at')
    search_fields = ('expression', 'operation')
    list_filter = ('operation', 'created_at')


# @admin.register(UserAnswer)
# class UserAnswerAdmin(admin.ModelAdmin):
#     list_display = (
        
#         'session',
#         'question',
#         'is_correct',
#         'is_flagged',
#         'is_skipped',
#         'submit_at'
#     )
#     list_filter = ('is_correct', 'is_flagged', 'is_skipped')


# @admin.register(Question)
# class QuestionAdmin(admin.ModelAdmin):
#     list_display = (
#         'category',
#         'is_multiple',
#         'text',
#         'explanation',
#     )
#     list_filter = ('category', 'is_multiple', 'text')