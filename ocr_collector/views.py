# ocr_collector/views.py

import os
import uuid
import random
import mimetypes
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import F
from .models import TextSource, HandwritingSample

# --- Frontend View ---
def index_view(request):
    """Serves the main single-page application."""
    return render(request, 'ocr_collector/index.html')

# --- Public API Views ---
import random
import re  # Import the regular expressions module
from django.http import JsonResponse
from .models import TextSource # Make sure to import your TextSource model
import random
import re
from django.http import JsonResponse
from .models import TextSource # Make sure to import your TextSource model

# --- CONTROL ---
# Define the desired word count range for the prompts here
MIN_WORDS = 25
MAX_WORDS = 40

def get_random_prompt(request):
    """
    Selects a random text snippet based on a word count range,
    chosen from a TextSource with weighted priority.
    """
    try:
        sources = TextSource.objects.all()
        if not sources:
            return JsonResponse({'error': 'No text sources available.'}, status=404)

        # Perform weighted random selection to get a single source
        population = list(sources)
        weights = [source.priority for source in population]
        random_source = random.choices(population, weights=weights, k=1)[0]

        # --- IMPROVEMENT ---
        # 1. Split the entire content into a list of words.
        # The .split() method naturally handles spaces, tabs, and newlines.
        words = random_source.content.split()

        # 2. Check if the source has enough words to meet the minimum.
        if len(words) < MIN_WORDS:
            return JsonResponse({
                'error': f"Source '{random_source.title}' has insufficient content (fewer than {MIN_WORDS} words)."
            }, status=400)

        # 3. Determine the exact number of words for this prompt.
        # It will be between MIN_WORDS and MAX_WORDS, but not more than the total words available.
        upper_bound = min(MAX_WORDS, len(words))
        num_words_to_take = random.randint(MIN_WORDS, upper_bound)
        
        # 4. Select a random starting point for the slice.
        max_start_index = len(words) - num_words_to_take
        start_index = random.randint(0, max_start_index)
        
        # 5. Extract the slice of words and join them back into a string.
        selected_words = words[start_index : start_index + num_words_to_take]
        prompt = " ".join(selected_words)

        return JsonResponse({'source_id': random_source.id, 'prompt_text': prompt})
    
    except Exception as e:
        # General exception handler for any other issues
        return JsonResponse({'error': f'An unexpected error occurred: {str(e)}'}, status=500)  
@csrf_exempt
def submit_sample(request):
    """Handles new sample submissions from the frontend."""
    if request.method == 'POST':
        try:
            is_for_other = request.POST.get('is_for_other') == 'true'
            
            contributor_id = None
            if is_for_other:
                # If submitting for someone else, generate a new random ID for this sample
                contributor_id = str(uuid.uuid4())
            else:
                # Otherwise, use the user's persistent session ID
                if not request.session.session_key:
                    request.session.create()
                contributor_id = request.session.session_key
            
            data = request.POST
            image_file = request.FILES.get('image')

            if not image_file:
                return JsonResponse({'error': 'Image file is required.'}, status=400)

            HandwritingSample.objects.create(
                source_text_id=data.get('source_id'),
                prompt_text=data.get('prompt_text'),
                image=image_file,
                contributor_id=contributor_id,
                age_range=data.get('age'),
                gender=data.get('gender'),
                writing_hand=data.get('hand'),
                occupation=data.get('occupation')
            )
            
            return JsonResponse({'status': 'success'}, status=201)
        except Exception as e:
            # For production, you might want more robust logging than just printing
            import traceback
            traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Only POST method is allowed.'}, status=405)

def get_stats(request):
    """Provides total sample and contributor counts."""
    total_samples = HandwritingSample.objects.count()
    total_contributors = HandwritingSample.objects.values('contributor_id').distinct().count()
    return JsonResponse({'total_samples': total_samples, 'total_contributors': total_contributors})

# --- Admin-Only Secure Views ---

@staff_member_required
def serve_protected_image(request, sample_id):
    """Securely serves an image from the private B2 bucket only to staff."""
    try:
        sample = HandwritingSample.objects.get(id=sample_id)
        image_file = sample.image.open('rb')
        content_type, _ = mimetypes.guess_type(sample.image.name)
        return HttpResponse(image_file.read(), content_type=content_type)
    except Exception:
        raise Http404("File not found or access denied.")

@staff_member_required
def download_single_image(request, sample_id):
    """Securely serves an image for download and increments the download counter."""
    try:
        sample = HandwritingSample.objects.get(id=sample_id)
        sample.download_count = F('download_count') + 1
        sample.save(update_fields=['download_count'])
        
        image_file = sample.image.open('rb')
        content_type, _ = mimetypes.guess_type(sample.image.name)
        
        response = HttpResponse(image_file.read(), content_type=content_type)
        response['Content-Disposition'] = f'attachment; filename="sample_{sample.id}.jpg"'
        return response
    except Exception:
        raise Http404("File not found or access denied.")

@staff_member_required
def get_all_sample_ids(request):
    """Returns a JSON list of all sample UUIDs for the local downloader script."""
    ids = list(HandwritingSample.objects.values_list('id', flat=True))
    return JsonResponse({'sample_ids': ids})