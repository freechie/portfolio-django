from django.core.management.base import BaseCommand

from django_portion.models import Project

PROJECTS = [
    {
        "title": "Portfolio Django",
        "description": (
            "Full-stack portfolio & publishing app built with Django 6, DRF, "
            "Wagtail 8, and React—with Docker Compose and GitHub Actions CI."
        ),
        "repo_link": "https://github.com/freechie/portfolio-django",
        "technologies": "Python, Django 6, Wagtail 8, React, Tailwind CSS, Docker",
        "status": "completed",
        "is_featured": True,
        "contribution_role": "Full-Stack Engineer",
        "tags": ["python", "django", "wagtail", "react"],
    },
    {
        "title": "Fusion Manaba",
        "description": (
            "TypeScript e-commerce storefront with server-rendered catalog and "
            "persistent cart built for a local bakery."
        ),
        "repo_link": "https://github.com/freechie/fusion-manaba",
        "technologies": "TypeScript, Next.js, PostgreSQL",
        "status": "in_progress",
        "is_featured": True,
        "contribution_role": "Full-Stack Engineer",
        "tags": ["typescript", "nextjs", "postgresql"],
    },
    {
        "title": "Global Economic Impact Analysis",
        "description": (
            "World Bank GDP analysis in current and constant 2015 dollars. "
            "Six Plotly charts and an ARIMA backtest."
        ),
        "repo_link": "https://github.com/freechie/global-economic-impact-analysis",
        "link": "https://global-economic-impact-analysis.vercel.app/",
        "technologies": "Python, Plotly, Jupyter, ARIMA",
        "status": "completed",
        "is_featured": True,
        "contribution_role": "Data Analyst & Developer",
        "tags": ["python", "data-analysis", "plotly"],
    },
    {
        "title": "IPEDS BI Practice",
        "description": (
            "Higher-ed BI & SQL workbench on NCES IPEDS data—automated "
            "schema/row-count checks, duplicate-record tests, and timed SQL/SSRS drills."
        ),
        "repo_link": "https://github.com/freechie/ipeds-bi-practice",
        "technologies": "Python, SQL, SSRS, NCES IPEDS",
        "status": "in_progress",
        "is_featured": False,
        "contribution_role": "BI & Data Engineer",
        "tags": ["python", "sql", "bi", "data-quality"],
    },
    {
        "title": "NightShift",
        "description": (
            "macOS menu bar app and CLI to control Night Shift warmth intensity "
            "with configurable max and ramp settings."
        ),
        "repo_link": "https://github.com/freechie/nightshift",
        "technologies": "Swift, macOS, CLI",
        "status": "in_progress",
        "is_featured": False,
        "contribution_role": "macOS Developer",
        "tags": ["swift", "macos", "cli"],
    },
    {
        "title": "openBard",
        "description": (
            "App that transcribes music notes from audio or a live session into "
            "an editable music score."
        ),
        "repo_link": "https://github.com/freechie/openBard",
        "technologies": "Swift, Audio Processing",
        "status": "in_progress",
        "is_featured": False,
        "contribution_role": "Creator & Developer",
        "tags": ["swift", "audio", "music"],
    },
    {
        "title": "C++20 Inventory CLI",
        "description": (
            "C++20 command-line application for managing inventory records "
            "with quantities, prices, dates, and validated CSV persistence."
        ),
        "repo_link": "https://github.com/freechie/cpp-inventory-cli",
        "technologies": "C++20, CSV, CLI",
        "status": "in_progress",
        "is_featured": False,
        "contribution_role": "Systems Developer",
        "tags": ["cpp", "cli"],
    },
    {
        "title": "Operating Systems Lab",
        "description": (
            "CPU scheduling in C and Java, producer-consumer synchronization, "
            "address translation, and virtual memory management."
        ),
        "repo_link": "https://github.com/freechie/operating-systems-coursework",
        "technologies": "C, Java, Concurrency, Virtual Memory",
        "status": "completed",
        "is_featured": False,
        "contribution_role": "Systems Developer",
        "tags": ["c", "java", "systems"],
    },
]


class Command(BaseCommand):
    help = "Idempotently seed flagship GitHub projects into the database."

    def handle(self, *args, **options):
        for entry in PROJECTS:
            tags = entry["tags"]
            defaults = {k: v for k, v in entry.items() if k not in ("repo_link", "tags")}
            project, created = Project.objects.update_or_create(
                repo_link=entry["repo_link"],
                defaults=defaults,
            )
            project.tags.set(tags)
            verb = "Created" if created else "Updated"
            self.stdout.write(f"{verb}: {project.title}")
