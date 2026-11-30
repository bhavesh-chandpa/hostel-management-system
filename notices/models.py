
from django.db import models


class Notice(models.Model):
    notice_id = models.AutoField(primary_key=True)

    title = models.CharField(max_length=50)
    content = models.TextField()

    posted_by = models.ForeignKey(
        "accounts.Staff",
        on_delete=models.PROTECT,
        db_column="posted_by",
        related_name="posted_notices",
    )

    posted_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "notice_table"
        verbose_name = "Notice"
        verbose_name_plural = "Notices"

    def __str__(self):
        return self.title
