"""Cover art direction.

Since the 2026-12 redesign every style owns its cover inside
assets/compositions/<template-id>.css (search for "COVER" in that file); the
shared cover grid lives in assets/compositions/_layouts.css. This module is
kept so older scripts that import cover_css() keep working.
"""


def cover_css(template):
    """Extra cover CSS for a template. Cover rules now live in the style file itself."""
    return ""
