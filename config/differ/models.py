from django.db import models

# Create your models here.
class HTMLSnapshot(models.Model):
    url = models.URLField(max_length=2000)
    html_content = models.TextField()
    captured_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-captured_at']
        indexes = [
            models.Index(fields=['url', '-captured_at']),
        ]
    
    def __str__(self):
        return f"{self.url} - {self.captured_at}"