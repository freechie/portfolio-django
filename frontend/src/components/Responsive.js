import React, { useState, useEffect, useMemo } from "react";

const STATUS_LABELS = {
  completed: "Completed",
  in_progress: "In Progress",
  archived: "Archived",
};

const STATUS_STYLES = {
  completed:
    "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border border-emerald-500/30",
  in_progress:
    "bg-amber-500/15 text-amber-700 dark:text-amber-300 border border-amber-500/30",
  archived:
    "bg-slate-200 dark:bg-slate-700 text-slate-600 dark:text-neutral-300",
};

const TAG_LABELS = {
  macos: "macOS",
  cli: "CLI",
  sql: "SQL",
  bi: "BI",
  nextjs: "Next.js",
  postgresql: "PostgreSQL",
  typescript: "TypeScript",
  javascript: "JavaScript",
  django: "Django",
  wagtail: "Wagtail",
  react: "React",
  python: "Python",
  plotly: "Plotly",
  swift: "Swift",
  cpp: "C++",
  "data-analysis": "Data Analysis",
  "data-quality": "Data Quality",
};

function formatTag(tag) {
  const key = tag.toLowerCase();
  if (TAG_LABELS[key]) {
    return TAG_LABELS[key];
  }
  return tag
    .split("-")
    .map((part) => (part ? part[0].toUpperCase() + part.slice(1) : ""))
    .join(" ");
}

class Project {
  constructor({
    id,
    title,
    description,
    contribution_role,
    created_at,
    updated_at,
    status,
    technologies,
    tags,
    images,
    repo_link,
    is_featured,
    link,
    detail_url,
  }) {
    this.id = id;
    this.title = title;
    this.description = description;
    this.contributionRole = contribution_role;
    this.createdAt = created_at;
    this.updatedAt = updated_at;
    this.status = status;
    this.technologies = technologies;
    this.tags = tags || [];
    this.images = images || [];
    this.repoLink = repo_link;
    this.isFeatured = is_featured;
    this.link = link;
    this.detailUrl = detail_url;
  }
}

export default function ProjectScroller() {
  const [projects, setProjects] = useState([]);
  const [activeTag, setActiveTag] = useState("all");
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/api/projects/")
      .then((response) => {
        if (!response.ok) {
          throw new Error(`Project request failed with ${response.status}`);
        }
        return response.json();
      })
      .then((data) => {
        const mapped = data.map((projectData) => new Project(projectData));
        mapped.sort((a, b) => Number(b.isFeatured) - Number(a.isFeatured));
        setProjects(mapped);
      })
      .catch(() => setError("Projects could not be loaded. Please try again."))
      .finally(() => setLoading(false));
  }, []);

  const allTags = useMemo(() => {
    const unique = new Set();
    projects.forEach((project) => {
      project.tags.forEach((tag) => unique.add(tag));
    });
    return Array.from(unique).sort();
  }, [projects]);

  const filteredProjects = useMemo(() => {
    const normalizedQuery = query.trim().toLowerCase();
    return projects.filter((project) => {
      const matchesTag =
        activeTag === "all" || project.tags.includes(activeTag);
      if (!matchesTag) {
        return false;
      }
      if (!normalizedQuery) {
        return true;
      }
      return (
        project.title.toLowerCase().includes(normalizedQuery) ||
        project.description.toLowerCase().includes(normalizedQuery) ||
        (project.technologies || "").toLowerCase().includes(normalizedQuery) ||
        project.tags.some(
          (tag) =>
            tag.toLowerCase().includes(normalizedQuery) ||
            formatTag(tag).toLowerCase().includes(normalizedQuery)
        )
      );
    });
  }, [projects, activeTag, query]);

  const hasActiveFilter = activeTag !== "all" || query.trim() !== "";

  function resetFilters() {
    setActiveTag("all");
    setQuery("");
  }

  if (loading) {
    return (
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <p role="status" className="text-slate-600 dark:text-neutral-300">
          Loading projects...
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <p role="alert" className="text-red-600 dark:text-red-400">
          {error}
        </p>
      </div>
    );
  }

  if (projects.length === 0) {
    return (
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <p className="text-slate-600 dark:text-neutral-300">
          No projects are available yet.
        </p>
      </div>
    );
  }

  return (
    <section className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="avatar-fade-in flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <div>
          <h1 className="text-4xl font-bold text-slate-900 dark:text-neutral-100">
            Projects
          </h1>
          <p className="text-sm text-slate-600 dark:text-neutral-400 mt-1">
            Showing {filteredProjects.length} of {projects.length}
          </p>
        </div>

        <div className="flex items-center gap-2">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter projects..."
            aria-label="Filter projects"
            className="w-full sm:w-64 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-900 px-3 py-1.5 text-sm text-slate-900 dark:text-neutral-100 focus:outline-none focus:ring-2 focus:ring-celestialblue-500"
          />
          {hasActiveFilter && (
            <button
              type="button"
              onClick={resetFilters}
              className="px-3 py-1.5 rounded-md text-sm font-medium text-slate-600 dark:text-neutral-300 hover:text-celestialblue-500 transition"
            >
              Clear
            </button>
          )}
        </div>
      </div>

      {allTags.length > 0 && (
        <div className="fade-wave-2 flex flex-wrap gap-2 mb-8">
          <button
            type="button"
            onClick={() => setActiveTag("all")}
            className={`px-3 py-1 rounded-full text-sm font-medium transition ${
              activeTag === "all"
                ? "bg-celestialblue-500 text-white"
                : "bg-slate-200 dark:bg-slate-800 text-slate-700 dark:text-neutral-300 hover:bg-slate-300 dark:hover:bg-slate-700"
            }`}
          >
            All
          </button>
          {allTags.map((tag) => (
            <button
              key={tag}
              type="button"
              onClick={() => setActiveTag(tag)}
              className={`px-3 py-1 rounded-full text-sm font-mono transition ${
                activeTag === tag
                  ? "bg-celestialblue-500 text-white"
                  : "bg-slate-200 dark:bg-slate-800 text-slate-700 dark:text-neutral-300 hover:bg-slate-300 dark:hover:bg-slate-700"
              }`}
            >
              {formatTag(tag)}
            </button>
          ))}
        </div>
      )}

      {filteredProjects.length === 0 ? (
        <div className="fade-wave-3 rounded-xl border border-slate-200 dark:border-slate-700 p-8 text-center">
          <p className="text-slate-600 dark:text-neutral-300 mb-3">
            No projects match your filter.
          </p>
          <button
            type="button"
            onClick={resetFilters}
            className="px-4 py-2 rounded-md bg-celestialblue-500 hover:bg-celestialblue-600 text-white text-sm font-semibold"
          >
            Reset filters
          </button>
        </div>
      ) : (
        <div className="fade-wave-3 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {filteredProjects.map((project) => (
            <article
              key={project.id}
              className="flex flex-col justify-between rounded-xl shadow-md p-6 bg-white dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700 hover:-translate-y-0.5 hover:shadow-lg hover:border-celestialblue-500 transition"
            >
              <div>
                {project.images.length > 0 && (
                  <img
                    className="rounded-lg w-full object-cover h-44 mb-4"
                    src={project.images[0].image}
                    alt={project.images[0].caption || `${project.title} preview`}
                  />
                )}

                <div className="flex flex-wrap items-center gap-1.5 mb-2">
                  {project.isFeatured && (
                    <span className="px-2 py-0.5 text-xs font-semibold rounded bg-sky-500/10 text-sky-600 dark:text-sky-400">
                      Featured
                    </span>
                  )}
                  {project.status && (
                    <span
                      className={`px-2 py-0.5 text-xs font-medium rounded ${
                        STATUS_STYLES[project.status] || STATUS_STYLES.archived
                      }`}
                    >
                      {STATUS_LABELS[project.status] || project.status}
                    </span>
                  )}
                </div>

                <h2 className="text-xl font-semibold text-slate-900 dark:text-neutral-100 mb-2">
                  <a
                    href={project.detailUrl}
                    className="hover:text-celestialblue-500 transition"
                  >
                    {project.title}
                  </a>
                </h2>

                <p className="text-sm text-slate-600 dark:text-neutral-300 mb-3">
                  {project.description}
                </p>

                {project.contributionRole && (
                  <p className="text-xs font-medium text-slate-500 dark:text-neutral-400 mb-4">
                    Role: {project.contributionRole}
                  </p>
                )}
              </div>

              <div>
                {project.tags.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 mb-4">
                    {project.tags.map((tag) => (
                      <button
                        key={tag}
                        type="button"
                        onClick={() => setActiveTag(tag)}
                        className="px-2 py-0.5 text-xs font-mono rounded bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-neutral-200 hover:bg-celestialblue-500 hover:text-white transition"
                      >
                        {formatTag(tag)}
                      </button>
                    ))}
                  </div>
                )}

                <div className="flex items-center justify-between pt-3 border-t border-slate-200 dark:border-slate-700 text-sm font-semibold">
                  <div className="flex items-center gap-4">
                    {project.repoLink && (
                      <a
                        href={project.repoLink}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-celestialblue-500 hover:text-celestialblue-700"
                      >
                        GitHub ↗
                      </a>
                    )}
                    {project.link && (
                      <a
                        href={project.link}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-emerald-600 dark:text-emerald-400 hover:underline"
                      >
                        Live ↗
                      </a>
                    )}
                  </div>
                  <a
                    href={project.detailUrl}
                    className="text-slate-600 dark:text-neutral-300 hover:text-celestialblue-500"
                  >
                    Details →
                  </a>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
