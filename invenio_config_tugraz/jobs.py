# SPDX-FileCopyrightText: 2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Jobs."""

from flask import current_app
from invenio_i18n import lazy_gettext as _
from invenio_vocabularies.jobs import ProcessDataStreamJob


class TUGrazImportAwardsProjectsJob(ProcessDataStreamJob):
    """Import awards from TU Graz projects API registered task."""

    description = _("Import awards from TU Graz research projects API")
    title = _("Import Awards TUG API")
    id = "import_awards_tug"

    @classmethod
    def build_task_arguments(cls, job_obj, since=None, **kwargs):
        """Process awards from TU Graz projects API."""
        return {
            "config": {
                "readers": [
                    {
                        "type": "tug-awards-http",
                        "args": {
                            "tug_api_url": current_app.config[
                                "CONFIG_TUGRAZ_TUG_API_URL"
                            ],
                            "tug_api_projects_endpoint": current_app.config[
                                "CONFIG_TUGRAZ_TUG_API_PROJECTS_ENDPOINT"
                            ],
                            "keycloak_options": current_app.config[
                                "CONFIG_TUGRAZ_TUG_API_KEYCLOAK_SETTINGS"
                            ],
                        },
                    },
                ],
                "transformers": [{"type": "tug-award"}],
                "writers": [
                    {"args": {"writer": {"type": "awards-service"}}, "type": "async"},
                ],
            },
        }
