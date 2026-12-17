import logging
from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Count, Q
from django_ratelimit.decorators import ratelimit

from rest_framework import viewsets
from taggit.models import Tag

from .models import Project, Skill, Resume
from .forms import ContactForm
from .serializers import ProjectSerializer

logger = logging.getLogger(__name__)

class ProjectViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Project.objects.prefetch_related('images', 'tags').all()
    serializer_class = ProjectSerializer

    def get_serializer_context(self):
        return super().get_serializer_context()

def index(request):
    featured = Project.objects.filter(is_featured=True).prefetch_related('images', 'tags')
    projects = featured if featured.exists() else Project.objects.prefetch_related('images', 'tags').all()[:3]
    tags_with_counts = Tag.objects.annotate(
        num_projects=Count('project')).order_by('-num_projects')
    display_items = {'projects': projects}

    return render(request, 'django_portion/index.html', {
        'display_items': display_items,
        'tags_with_counts': tags_with_counts,
        'projects': projects,
    })

def devtools(request):
    return render(request, 'django_portion/devtools.html')

def algorithms(request):
    return render(request, 'django_portion/algorithms.html')

def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    return render(request, 'django_portion/project_detail.html', {'project': project})

def skills_index(request):
    skills = Skill.objects.all()
    tags_with_counts = Tag.objects.annotate(count=Count(
        'taggit_taggeditem_items')).filter(count__gt=0).order_by('name')

    context = {
        'skills': skills,
        'tags_with_counts': tags_with_counts,
    }
    return render(request, 'django_portion/skills_index.html', context)

def blog_by_tag(request, tag_name):
    projects = Project.objects.filter(tags__name__in=[tag_name])
    display_items = {'projects': projects}
    
    tags_with_counts = Tag.objects.annotate(
        num_projects=Count('project', filter=Q(project__tags__name=tag_name), distinct=True)
    ).filter(
        Q(project__tags__name=tag_name)
    ).distinct()

    tags_with_aggregated_counts = [{
        'name': tag.name,
        'count': tag.num_projects
    } for tag in tags_with_counts]

    return render(request, 'django_portion/tagged_content.html', {
        'display_items': display_items,
        'tags_with_counts': tags_with_aggregated_counts,
    })

def about_me(request):
    return render(request, 'django_portion/about_me.html')

def resume(request):
    tags_with_counts = Tag.objects.annotate(count=Count(
        'taggit_taggeditem_items')).filter(count__gt=0).order_by('name')
    resume = Resume.objects.first()

    context = {
        'tags_with_counts': tags_with_counts,
        'resume': resume,
    }
    return render(request, 'django_portion/resume.html', context)

@ratelimit(key='ip', rate='5/m', method='POST', block=True)
def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']
            email_message = EmailMessage(
                subject=f"[Portfolio Contact] {subject}",
                body=f"From: {name} <{email}>\n\n{message}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[settings.CONTACT_EMAIL],
                reply_to=[email],
            )
            try:
                email_message.send(fail_silently=False)
            except Exception:
                logger.exception("Failed to send contact form email")
                messages.error(
                    request,
                    "Unable to send your message right now. Please email me directly.",
                )
            else:
                messages.success(request, "Thanks! Your message has been sent.")
                return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'django_portion/contact.html', {'form': form})
