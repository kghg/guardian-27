"""Supported V8 launcher: never initializes AI, even with a legacy AI configuration."""
from server import main
if __name__ == '__main__':main(profile='rules-only')
