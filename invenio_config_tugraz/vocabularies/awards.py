# SPDX-FileCopyrightText: 2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Custom TU Graz awards datastreams."""

import requests
from invenio_vocabularies.datastreams.readers import BaseReader
from invenio_vocabularies.datastreams.transformers import BaseTransformer
from keycloak import KeycloakOpenID


class TUGrazAwardsReader(BaseReader):
    """TU Graz Research Projects Reader."""

    def __init__(
        self,
        tug_api_url: str,
        tug_api_projects_endpoint: str,
        keycloak_options: dict,
        *args,
        **kwargs,
    ) -> None:
        """Constructor."""
        self._keycloak_tug_api = KeycloakOpenID(**keycloak_options)
        self._tug_api_url = tug_api_url
        self._tug_api_projects_endpoint = tug_api_projects_endpoint
        super().__init__(*args, **kwargs)

    def _get_token(self) -> str:
        return self._keycloak_tug_api.token(grant_type="client_credentials").get(
            "access_token",
        )

    def _iter(self, fp, *args, **kwargs) -> None:
        """Iterator."""
        raise NotImplementedError(
            "TUGrazAwardsReader calls the API in the read method and yields directly from there.",
        )

    def read(self, item=None, *args, **kwargs):
        """Read projects from TU Graz API."""
        headers = {"Authorization": f"Bearer {self._get_token()}"}

        resp = None
        page_idx = 1
        while not (resp and not resp.json()["hydra:member"]):
            params = {
                "page": page_idx,
                "perPage": 100,
            }

            resp = requests.get(
                self._tug_api_url + self._tug_api_projects_endpoint,
                headers=headers,
                params=params,
            )

            members = resp.json()["hydra:member"] if resp.status_code == 200 else []

            page_idx += 1

            yield from members


class TUGrazProjectTransformer(BaseTransformer):
    """Transformer for TU Graz project records."""

    def apply(self, stream_entry, **kwargs):
        """Apply the transformation to the stream entry."""
        record = stream_entry.entry

        funder_id = "N/A"
        code = "N/A"

        award = {
            "id": f"{funder_id}::{record["code"]}",
            "number": code,
            "title": {"en": record["name"]},
            "funder": {"id": "N/A"},
        }

        if "startDate" in record:
            award["start_date"] = record["startDate"]
        if "endDate" in record:
            award["end_date"] = record["endDate"]
        if "description" in record:
            award["description"] = {"en": record["description"]}

        stream_entry.entry = award
        return stream_entry


VOCABULARIES_DATASTREAM_READERS = {
    "tug-awards-http": TUGrazAwardsReader,
}

VOCABULARIES_DATASTREAM_TRANSFORMERS = {
    "tug-award": TUGrazProjectTransformer,
}
