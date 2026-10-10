from django.conf import settings
from django.db import models
from django.db.models import Q


class Work(models.Model):
    class State(models.TextChoices):
        DRAFT = "draft", "Черновик"
        SUBMITTED = "submitted", "На проверке"
        GRADED = "graded", "Оценена"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    state = models.CharField(max_length=10, choices=State, default=State.DRAFT)
    score = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(state__in=["draft", "submitted"], score__isnull=True)
                    | Q(state="graded", score__isnull=False, score__gte=1, score__lte=5)
                ),
                name="work_score_matches_state",
            ),
        ]
