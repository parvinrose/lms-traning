from django.db import models
from django.core.exceptions import ValidationError


def validate_not_empty(value):
    if not value or not value.strip():
        raise ValidationError("This field cannot be empty.")


class Branch(models.Model):
    branch_name = models.CharField(
        max_length=150,
        validators=[validate_not_empty],
        help_text="Name of the rental branch (required)"
    )
    city = models.CharField(max_length=100)
    address = models.CharField(max_length=255)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "branches"
        ordering = ["branch_name"]

    def clean(self):
        if not self.branch_name or not self.branch_name.strip():
            raise ValidationError({"branch_name": "Branch name cannot be empty."})

    def __str__(self):
        return f"{self.branch_name} ({self.city})"
