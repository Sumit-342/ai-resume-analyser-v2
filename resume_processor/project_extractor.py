from pydantic import BaseModel, Field

class Project(BaseModel):
    name: str = Field(
        description="Name of the project"
    )

    technologies: list[str] = Field(
        default_factory=list,
        description="Technologies explicitly mentioned in the project"
    )

    github_url: str | None = Field(
        default=None,
        description="Associated GitHub repository URL, if available"
    )

    live_demo_url: str | None = Field(
        default=None,
        description="Associated live demo URL, if available"
    )

    start_line: int = Field(
        description="Starting line index, inclusive"
    )

    end_line: int = Field(
        description="Ending line index, exclusive"
    )


class ProjectsExtraction(BaseModel):
    projects: list[Project] = Field(
        default_factory=list,
        description="All projects identified in the resume section"
    )

    def validate_boundaries(self, total_lines: int):
        for project in self.projects:
            if not (
                0 <= project.start_line
                < project.end_line
                <= total_lines
            ):
                raise ValueError(
                    f"Invalid boundaries for project: {project.name}"
                )

    def validate_overlaps(self):
        sorted_projects = sorted(
            self.projects,
            key=lambda project: project.start_line
        )

        for current, next_project in zip(
            sorted_projects,
            sorted_projects[1:]
        ):
            if current.end_line > next_project.start_line:
                raise ValueError(
                    f"Overlapping projects: "
                    f"{current.name} and {next_project.name}"
                )


def prepare_projects_text(full_text: str, start_line: int, end_line: int):
    resume_lines = full_text.splitlines()

    # Extract only the Projects section
    projects_lines = resume_lines[start_line:end_line]

    # Number lines relative to the Projects section
    numbered_lines = [
        f"[{index}] {line}"
        for index, line in enumerate(projects_lines)
    ]

    projects_text = "\n".join(numbered_lines)

    return projects_text, projects_lines



def filter_project_hyperlinks(projects_lines: list[str], hyperlinks: list[dict]):
    project_line_set = {
        line.strip()
        for line in projects_lines
        if line.strip()
    }

    project_text = " ".join(
        line.strip()
        for line in projects_lines
        if line.strip()
    )

    project_hyperlinks = []

    for link in hyperlinks:
        line_text = link["line_text"].strip()

        # First check: exact line match
        if line_text in project_line_set:
            project_hyperlinks.append(link)
            continue

        # Fallback: check across adjacent lines
        normalized_line = " ".join(line_text.split())

        if normalized_line in project_text:
            project_hyperlinks.append(link)

    return project_hyperlinks



