from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class ClassSession(models.Model):
    scheduled_at = models.DateTimeField(
        verbose_name="Data e horário"
    )

    duration_minutes = models.IntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Duração em minutos"
    )

    description = models.TextField(
        verbose_name="Descrição"
    )

    modality = models.ForeignKey(
        "modality.Modality",
        on_delete=models.PROTECT,
        related_name="class_sessions",
        verbose_name="Modalidade"
    )

    room = models.ForeignKey(
        "rooms.Room",
        on_delete=models.PROTECT,
        related_name="class_sessions",
        verbose_name="Sala"
    )

    instructor = models.ForeignKey(
        "employee.Employee",
        on_delete=models.PROTECT,
        related_name="class_sessions",
        verbose_name="Instrutor"
    )

    class Meta:
        verbose_name = "Sessão de Aula"
        verbose_name_plural = "Sessões de Aula"
        ordering = ["scheduled_at"]

    def __str__(self):
        hora_local = timezone.localtime(self.scheduled_at) if self.scheduled_at else None
        data_formatada = hora_local.strftime("%d/%m/%Y %H:%M") if hora_local else ""
        return f"{self.description} - {data_formatada}"