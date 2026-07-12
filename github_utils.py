from __future__ import annotations

from datetime import datetime, timezone

from github import Github
from github.GithubException import GithubException, RateLimitExceededException, UnknownObjectException


def create_remediation_pr(
    repo_name: str,
    github_token: str,
    file_path: str,
    new_content: str,
    commit_message: str,
    pr_title: str,
    pr_body: str,
) -> str:
    """Create a remediation PR on GitHub from a new branch off develop.

    Args:
        repo_name: Repository in owner/name format.
        github_token: Personal access token or GitHub App token.
        file_path: Path to file to update/create in the repository.
        new_content: Full file content to commit.
        commit_message: Commit message for the file change.
        pr_title: Pull request title.
        pr_body: Pull request body/description.

    Returns:
        The created pull request URL.

    Raises:
        RuntimeError: For invalid auth, missing branch, API/rate-limit issues, or other failures.
    """
    github_client = Github(github_token)

    try:
        # Validate token early.
        github_client.get_user().login
        repo = github_client.get_repo(repo_name)

        base_branch_name = "develop"
        base_branch = repo.get_branch(base_branch_name)

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        new_branch_name = f"fix/data-pipeline-error-{timestamp}"

        repo.create_git_ref(ref=f"refs/heads/{new_branch_name}", sha=base_branch.commit.sha)

        try:
            existing_file = repo.get_contents(file_path, ref=new_branch_name)
            repo.update_file(
                path=file_path,
                message=commit_message,
                content=new_content,
                sha=existing_file.sha,
                branch=new_branch_name,
            )
        except UnknownObjectException:
            repo.create_file(
                path=file_path,
                message=commit_message,
                content=new_content,
                branch=new_branch_name,
            )

        pull_request = repo.create_pull(
            title=pr_title,
            body=pr_body,
            head=new_branch_name,
            base=base_branch_name,
        )

        return pull_request.html_url

    except RateLimitExceededException as exc:
        reset_dt = github_client.get_rate_limit().core.reset
        wait_seconds = max(int((reset_dt - datetime.now(timezone.utc)).total_seconds()), 0)
        raise RuntimeError(
            f"GitHub API rate limit exceeded. Retry in about {wait_seconds} seconds (reset at {reset_dt.isoformat()})."
        ) from exc
    except GithubException as exc:
        message = str(exc.data) if getattr(exc, "data", None) else str(exc)
        if exc.status == 403 and "rate limit" in message.lower():
            reset_dt = github_client.get_rate_limit().core.reset
            wait_seconds = max(int((reset_dt - datetime.now(timezone.utc)).total_seconds()), 0)
            raise RuntimeError(
                f"GitHub API rate limit exceeded. Retry in about {wait_seconds} seconds (reset at {reset_dt.isoformat()})."
            ) from exc
        raise RuntimeError(f"GitHub API error ({exc.status}): {message}") from exc
    except Exception as exc:
        raise RuntimeError(f"Failed to create remediation PR: {exc}") from exc
    finally:
        github_client.close()
