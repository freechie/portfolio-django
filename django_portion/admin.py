from django.contrib import admin
from .models import Project, Skill, Resume, ProjectImage

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'is_featured', 'created_at', 'updated_at')
    list_filter = ('status', 'is_featured', 'created_at', 'updated_at')
    search_fields = ('title', 'description', 'technologies')

@admin.register(ProjectImage)
class ProjectImageAdmin(admin.ModelAdmin):
    list_display = ['project', 'caption']
    list_filter = ['project']

admin.site.register(Skill)
admin.site.register(Resume)
