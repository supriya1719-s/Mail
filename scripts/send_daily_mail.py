import mimetypes
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path


def get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Missing required environment variable: {name}. "
            "Add it in GitHub repository secrets or as an environment variable."
        )
    return value


def parse_recipients(raw_value: str) -> list[str]:
    recipients: list[str] = []
    for item in raw_value.replace(";", ",").split(","):
        candidate = item.strip()
        if candidate and not candidate.startswith("#"):
            recipients.append(candidate)
    return recipients


def load_recipients() -> list[str]:
    env_recipients = os.getenv("RECIPIENTS", "").strip()
    if env_recipients:
        return parse_recipients(env_recipients)

    recipients_file = os.getenv("RECIPIENTS_FILE", "data/recipients.txt")
    path = Path(recipients_file)
    if path.exists():
        content = path.read_text(encoding="utf-8")
        return parse_recipients(content)

    return []


def attach_resume(message: EmailMessage) -> None:
    resume_path = os.getenv("RESUME_PATH", "resume/Supriya_Singh_Resume.pdf")
    path = Path(resume_path)

    if not path.exists():
        print(f"Resume file not found at {path}; skipping attachment.")
        return

    content_type, _ = mimetypes.guess_type(str(path))
    if content_type is None:
        content_type = "application/octet-stream"

    maintype, subtype = content_type.split("/", 1)
    with path.open("rb") as resume_file:
        message.add_attachment(
            resume_file.read(),
            maintype=maintype,
            subtype=subtype,
            filename=path.name,
        )
    print(f"Attached resume: {path}")


def main() -> None:
    try:
        smtp_host = get_required_env("SMTP_HOST")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_username = get_required_env("SMTP_USERNAME")
        smtp_password = get_required_env("SMTP_PASSWORD")
        from_email = get_required_env("FROM_EMAIL")
    except RuntimeError as exc:
        print(str(exc))
        raise SystemExit(1) from exc

    recipients = load_recipients()
    if not recipients:
        raise RuntimeError("No recipients were provided. Add emails to RECIPIENTS or data/recipients.txt")

    subject = os.getenv("SUBJECT", "Application for DevOps / SRE Role - Pune")
    body = os.getenv(
        "BODY",
        "Hi Hiring Team,\n\n"
        "I am Supriya Singh, currently working as an SRE at Equifax with 2+ years of experience in operations, automation, and reliability engineering. "
        "I am interested in exploring DevOps opportunities in Pune and would appreciate your consideration for relevant openings.\n\n"
        "I have attached my resume for your review.\n\n"
        "You can reach me at singhsupriya1719@gmail.com or connect with me on LinkedIn: https://www.linkedin.com/in/supriya-singh-b7585a1b6/\n\n"
        "Thank you for your time and consideration.\n\n"
        "Best regards,\n"
        "Supriya Singh",
    )

    message = EmailMessage()
    message["From"] = from_email
    message["To"] = ", ".join(recipients)
    message["Subject"] = subject
    message.set_content(body)
    attach_resume(message)

    dry_run = os.getenv("DRY_RUN", "").strip().lower() in {"1", "true", "yes", "on"}
    if dry_run:
        print("Dry run enabled; email was not sent.")
        return

    with smtplib.SMTP(smtp_host, smtp_port) as smtp:
        smtp.starttls()
        smtp.login(smtp_username, smtp_password)
        smtp.send_message(message)

    print(f"Email sent successfully to {len(recipients)} recipient(s).")


if __name__ == "__main__":
    main()
