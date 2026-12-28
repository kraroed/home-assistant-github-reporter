"""Constants for the Home Assistant GitHub Reporter integration."""

DOMAIN = "github_reporter"

CONF_OWNER = "owner"
CONF_REPOSITORY = "repository"
CONF_TOKEN = "token"
CONF_BRANCH = "branch"
CONF_REPORT_DIRECTORY = "report_directory"

DEFAULT_BRANCH = "main"
DEFAULT_REPORT_DIRECTORY = "home-assistant-reports"
GITHUB_API_BASE = "https://api.github.com"
GITHUB_API_VERSION = "2022-11-28"
REQUEST_TIMEOUT_SECONDS = 10

SERVICE_GENERATE_REPORT = "generate_report"\nSERVICE_UPLOAD_REPORT = "upload_report"
