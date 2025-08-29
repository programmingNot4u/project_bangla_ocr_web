# ocr_collector/admin.py

import csv
from django.contrib import admin
from django.http import HttpResponse
from django.urls import reverse
from django.utils.html import format_html
from .models import TextSource, HandwritingSample

@admin.register(TextSource)
class TextSourceAdmin(admin.ModelAdmin):
    """Admin view for TextSource."""
    list_display = ('title', 'source_details', 'priority', 'created_at')
    # Make the priority field directly editable from the list view
    list_editable = ('priority',)
    search_fields = ('title', 'content')
    list_filter = ('priority',)

@admin.register(HandwritingSample)
class HandwritingSampleAdmin(admin.ModelAdmin):
    """Admin view for HandwritingSample."""
    list_display = ('id', 'source_text', 'contributor_id', 'submitted_at', 'image_preview_list', 'download_count')
    list_filter = ('age_range', 'gender', 'writing_hand', 'occupation')
    
    # Display all fields as read-only, including our custom methods
    readonly_fields = (
        'id', 'source_text', 'prompt_text', 'contributor_id', 'submitted_at', 
        'age_range', 'gender', 'writing_hand', 'occupation', 
        'image_preview_detail', 'download_link', 'download_count'
    )
    
    # Add our custom CSV export action
    actions = ["export_as_csv"]

    def image_preview_detail(self, obj):
        """Generates a secure preview link for the image in the detail view."""
        url = reverse('serve_protected_image', kwargs={'sample_id': obj.id})
        return format_html('<img src="{}" style="max-width: 400px; max-height: 400px;" />', url)
    image_preview_detail.short_description = 'Handwriting Sample Image'

    def image_preview_list(self, obj):
        """A smaller preview for the list view."""
        url = reverse('serve_protected_image', kwargs={'sample_id': obj.id})
        return format_html('<img src="{}" width="150" />', url)
    image_preview_list.short_description = 'Image Preview'

    def download_link(self, obj):
        """Generates a secure download link for the image."""
        url = reverse('download_single_image', kwargs={'sample_id': obj.id})
        return format_html('<a href="{}" class="button">Download Image</a>', url)
    download_link.short_description = 'Actions'

    def export_as_csv(self, request, queryset):
        """Admin action to export selected samples to a CSV file."""
        meta = self.model._meta
        field_names = [field.name for field in meta.fields]

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename={meta}.csv'
        writer = csv.writer(response)

        writer.writerow(field_names)
        for obj in queryset:
            writer.writerow([getattr(obj, field) for field in field_names])

        return response
    export_as_csv.short_description = "Export Selected Samples as CSV"