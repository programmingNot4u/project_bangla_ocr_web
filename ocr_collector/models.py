import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator



class TextSource(models.Model):
    title = models.CharField(max_length=200)
    source_details = models.CharField(max_length=200, blank=True, help_text="e.g., Book name, author, website URL")
    content = models.TextField(help_text="Paste the full raw text here.")
    
    # Priority field to control how often a source is shown
    priority = models.PositiveIntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        help_text="Enter a number from 1 to 100. Higher numbers are shown more often."
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class HandwritingSample(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_text = models.ForeignKey(TextSource, on_delete=models.SET_NULL, null=True, blank=True)
    prompt_text = models.TextField()
    image = models.ImageField(upload_to='handwriting_samples/')
    contributor_id = models.CharField(max_length=100)

    # Metadata fields
    age_range = models.CharField(max_length=10, blank=True)
    gender = models.CharField(max_length=10, blank=True)
    writing_hand = models.CharField(max_length=10, blank=True)
    occupation = models.CharField(max_length=20, blank=True)
    
    # Download counter for admin tracking
    download_count = models.PositiveIntegerField(default=0)
    
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Sample {self.id}"