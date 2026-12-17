from django.core import mail
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from .models import Project, Skill, Resume

class ProjectModelTest(TestCase):
    def setUp(self):
        self.project = Project.objects.create(
            title="Test Project",
            description="A test description",
            repo_link="http://example.com"
        )

    def test_project_string_representation(self):
        self.assertEqual(str(self.project), "Test Project")

    def test_project_defaults(self):
        self.assertEqual(self.project.status, 'in_progress')
        self.assertFalse(self.project.is_featured)

    def test_project_api_uses_the_public_read_only_contract(self):
        self.project.tags.add("django")

        response = self.client.get("/api/projects/")

        self.assertEqual(response.status_code, 200)
        project = response.json()[0]
        self.assertEqual(
            set(project),
            {
                "id",
                "title",
                "description",
                "contribution_role",
                "created_at",
                "updated_at",
                "status",
                "technologies",
                "tags",
                "images",
                "repo_link",
                "is_featured",
                "link",
                "detail_url",
            },
        )
        self.assertEqual(project["tags"], ["django"])
        self.assertTrue(project["detail_url"].endswith(f"/projects/{self.project.pk}/"))


class SkillModelTest(TestCase):
    def setUp(self):
        self.skill = Skill.objects.create(
            name="Python",
            proficiency=90
        )

    def test_skill_string_representation(self):
        self.assertEqual(str(self.skill), "Python")


class ViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Create dummy resume for resume view
        Resume.objects.create(title="My Resume", upload="resume.pdf")

    def test_index_view(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'django_portion/index.html')

    def test_project_index_view(self):
        response = self.client.get(reverse('project_index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'frontend/index.html')

    def test_skills_index_view(self):
        response = self.client.get(reverse('skills_index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'django_portion/skills_index.html')

    def test_about_me_view(self):
        response = self.client.get(reverse('about_me'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'django_portion/about_me.html')

    def test_contact_view(self):
        response = self.client.get(reverse('contact'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'django_portion/contact.html')

    def test_resume_view(self):
        response = self.client.get(reverse('resume'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'django_portion/resume.html')

    def test_resume_view_empty(self):
        # Delete the setup resume to test empty state
        Resume.objects.all().delete()
        response = self.client.get(reverse('resume'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'django_portion/resume.html')
        self.assertIsNone(response.context['resume'])

    def test_project_detail_404(self):
        # Test accessing a non-existent project ID
        response = self.client.get(reverse('project_detail', args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_blog_by_tag_empty(self):
        # Test accessing a tag that doesn't exist
        response = self.client.get(reverse('blog_by_tag', args=['nonexistent']))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'django_portion/tagged_content.html')
        self.assertEqual(len(response.context['display_items']['projects']), 0)


class IntegratedSubpagesTests(TestCase):
    def test_devtools_page_renders_with_static_assets_and_nonce(self):
        response = self.client.get(reverse('devtools'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'django_portion/devtools.html')
        self.assertTemplateUsed(response, 'django_portion/base.html')
        self.assertContains(response, "Dotfiles")
        self.assertContains(response, "https://github.com/freechie/dotfiles")
        self.assertContains(response, "nonce=")

    def test_algorithms_page_renders_with_static_assets_and_nonce(self):
        response = self.client.get(reverse('algorithms'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'django_portion/algorithms.html')
        self.assertTemplateUsed(response, 'django_portion/base.html')
        self.assertContains(response, "Introduction to Algorithms")
        self.assertContains(response, "https://github.com/freechie/intro-to-algorithms")


@override_settings(RATELIMIT_ENABLE=False)
class ContactViewTests(TestCase):
    def test_contact_get_renders_form(self):
        response = self.client.get(reverse('contact'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('form', response.context)
        self.assertContains(response, 'name="email"')

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    )
    def test_contact_post_valid_sends_email_and_redirects(self):
        from captcha.models import CaptchaStore

        captcha = CaptchaStore.objects.create(response='test', challenge='test')
        response = self.client.post(
            reverse('contact'),
            {
                'name': 'Jane Doe',
                'email': 'jane@example.com',
                'subject': 'Engineering Role',
                'message': 'Hello, let us connect.',
                'captcha_0': captcha.hashkey,
                'captcha_1': 'test',
            },
        )
        self.assertRedirects(response, reverse('contact'))
        self.assertEqual(len(mail.outbox), 1)
        sent = mail.outbox[0]
        self.assertEqual(sent.subject, '[Portfolio Contact] Engineering Role')
        self.assertEqual(sent.reply_to, ['jane@example.com'])
        self.assertIn('Jane Doe', sent.body)

    def test_contact_post_invalid_shows_errors_without_sending(self):
        response = self.client.post(
            reverse('contact'),
            {
                'name': '',
                'email': 'not-an-email',
                'subject': '',
                'message': '',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['form'].is_valid())
        self.assertEqual(len(mail.outbox), 0)
        self.assertContains(response, "nonce=")
