#!/usr/bin/env python3
"""Manage Jira Version related work links for Sky v2 Releases."""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any


AUTH_MODE_ALIASES = {
    'basic': 'basic',
    'api-token': 'basic',
    'api_token': 'basic',
    'bearer': 'bearer',
    'oauth': 'bearer',
    'oauth2': 'bearer',
    '3lo': 'bearer',
}


def build_base_url(site: str | None, cloud_id: str | None) -> str:
    if site and cloud_id:
        raise SystemExit(
            'Ambiguous Jira destination: configure exactly one of site or cloud ID.'
        )
    if cloud_id:
        return f'https://api.atlassian.com/ex/jira/{cloud_id.strip()}'
    if not site:
        raise SystemExit(
            'Missing Jira destination: pass --site or configure ATLASSIAN_SITE, '
            'or provide ATLASSIAN_CLOUD_ID.'
        )
    if not site.startswith('https://'):
        raise SystemExit('Jira --site must use HTTPS.')
    return site.rstrip('/')


def normalize_auth_mode(value: str | None) -> str:
    if not value or not value.strip():
        raise SystemExit(
            'Missing authentication mode: pass --auth-mode or configure '
            'ATLASSIAN_AUTH_MODE as basic or bearer.'
        )
    raw_mode = value.strip().casefold()
    try:
        return AUTH_MODE_ALIASES[raw_mode]
    except KeyError as error:
        supported = ', '.join(sorted(AUTH_MODE_ALIASES))
        raise SystemExit(
            f'Unsupported ATLASSIAN_AUTH_MODE "{value}". Supported values: {supported}.'
        ) from error


def build_basic_auth_header(email: str, token: str) -> str:
    encoded = base64.b64encode(f'{email}:{token}'.encode('utf-8')).decode('ascii')
    return f'Basic {encoded}'


def build_auth_header(email: str | None, token: str, auth_mode: str) -> str:
    if auth_mode == 'bearer':
        return f'Bearer {token}'
    if not email:
        raise SystemExit('Missing ATLASSIAN_EMAIL for basic API token authentication.')
    return build_basic_auth_header(email, token)


def load_credentials(requested_auth_mode: str | None) -> tuple[str | None, str, str]:
    auth_mode = normalize_auth_mode(requested_auth_mode)

    if auth_mode == 'bearer':
        token = os.environ.get('ATLASSIAN_OAUTH_ACCESS_TOKEN')
        if not token:
            raise SystemExit(
                'Missing OAuth access token: set ATLASSIAN_OAUTH_ACCESS_TOKEN.'
            )
        return None, token, auth_mode

    email = os.environ.get('ATLASSIAN_EMAIL')
    token = os.environ.get('ATLASSIAN_API_TOKEN')
    if not email or not token:
        raise SystemExit(
            'Missing credentials: set ATLASSIAN_EMAIL and ATLASSIAN_API_TOKEN.'
        )
    return email, token, auth_mode


def resolve_destination(
    cli_site: str | None,
    cli_cloud_id: str | None,
) -> tuple[str | None, str | None]:
    if cli_site or cli_cloud_id:
        return cli_site, cli_cloud_id
    env_site = os.environ.get('ATLASSIAN_SITE')
    env_cloud_id = os.environ.get('ATLASSIAN_CLOUD_ID')
    if env_site and env_cloud_id:
        raise SystemExit(
            'Ambiguous Jira destination: ATLASSIAN_SITE and ATLASSIAN_CLOUD_ID '
            'are both configured.'
        )
    return env_site, env_cloud_id


def build_payload(category: str, title: str, url: str) -> dict[str, str]:
    payload = {
        'category': category.strip(),
        'title': title.strip(),
        'url': url.strip(),
    }
    missing = [key for key, value in payload.items() if not value]
    if missing:
        raise ValueError(f'Missing required related work field(s): {", ".join(missing)}')
    return payload


def normalize(value: Any) -> str:
    return str(value or '').strip().casefold()


def related_work_exists(existing: list[dict[str, Any]], payload: dict[str, str]) -> bool:
    target_url = normalize(payload.get('url'))
    target_title = normalize(payload.get('title'))
    for item in existing:
        if target_url and normalize(item.get('url')) == target_url:
            return True
        if target_title and normalize(item.get('title')) == target_title:
            return True
    return False


class JiraClient:
    def __init__(self, base_url: str, email: str | None, token: str, auth_mode: str):
        self.base_url = base_url.rstrip('/')
        self.auth_header = build_auth_header(email, token, auth_mode)

    def request(self, method: str, path: str, payload: dict[str, Any] | None = None) -> Any:
        body = None
        headers = {
            'Accept': 'application/json',
            'Authorization': self.auth_header,
        }
        if payload is not None:
            body = json.dumps(payload).encode('utf-8')
            headers['Content-Type'] = 'application/json'

        req = urllib.request.Request(
            f'{self.base_url}{path}',
            data=body,
            headers=headers,
            method=method,
        )
        try:
            with urllib.request.urlopen(req) as response:
                response_body = response.read().decode('utf-8')
                if not response_body:
                    return None
                return json.loads(response_body)
        except urllib.error.HTTPError as error:
            error.read()
            raise SystemExit(
                f'Jira API {method} {path} failed: {error.code} {error.reason}\n'
                'Response body redacted.\n'
                'Check auth mode, token scopes, and Jira project permissions. API tokens use '
                'Basic auth with useremail:api_token. OAuth 2.0 3LO access tokens use Bearer '
                'auth and must pass /oauth/token/accessible-resources. Related work writes '
                'require write:jira-work or granular write:issue:jira plus Edit issues and '
                'Resolve issues.'
            ) from error

    def list_related_work(self, version_id: str) -> list[dict[str, Any]]:
        result = self.request('GET', f'/rest/api/3/version/{version_id}/relatedwork')
        return result if isinstance(result, list) else []

    def create_related_work(self, version_id: str, payload: dict[str, str]) -> dict[str, Any]:
        result = self.request('POST', f'/rest/api/3/version/{version_id}/relatedwork', payload)
        return result if isinstance(result, dict) else {}


def add_related_work(
    client: JiraClient,
    version_id: str,
    payload: dict[str, str],
    skip_existing: bool = True,
) -> dict[str, Any]:
    existing = client.list_related_work(version_id)
    if skip_existing and related_work_exists(existing, payload):
        return {'status': 'skipped', 'reason': 'already exists', 'payload': payload}
    created = client.create_related_work(version_id, payload)
    return {'status': 'created', 'relatedWork': created}


def load_batch(path: str) -> list[dict[str, str]]:
    with open(path, 'r', encoding='utf-8') as batch_file:
        raw = json.load(batch_file)
    if not isinstance(raw, list):
        raise SystemExit('Batch file must contain a JSON array.')
    return [build_payload(item.get('category', ''), item.get('title', ''), item.get('url', '')) for item in raw]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description='Manage Jira Version related work links.')
    destination = parser.add_mutually_exclusive_group()
    destination.add_argument('--site')
    destination.add_argument('--cloud-id')
    parser.add_argument('--auth-mode', default=os.environ.get('ATLASSIAN_AUTH_MODE'))
    parser.add_argument('--version-id', required=True)
    subparsers = parser.add_subparsers(dest='command', required=True)

    subparsers.add_parser('list')

    add_parser = subparsers.add_parser('add')
    add_parser.add_argument('--category', required=True)
    add_parser.add_argument('--title', required=True)
    add_parser.add_argument('--url', required=True)
    add_parser.add_argument('--allow-duplicate', action='store_true')

    batch_parser = subparsers.add_parser('batch')
    batch_parser.add_argument('--file', required=True)
    batch_parser.add_argument('--allow-duplicate', action='store_true')

    return parser


def main() -> int:
    args = build_parser().parse_args()
    site, cloud_id = resolve_destination(args.site, args.cloud_id)
    email, token, auth_mode = load_credentials(args.auth_mode)
    client = JiraClient(build_base_url(site, cloud_id), email, token, auth_mode)

    if args.command == 'list':
        print(json.dumps(client.list_related_work(args.version_id), indent=2, ensure_ascii=False))
        return 0

    if args.command == 'add':
        payload = build_payload(args.category, args.title, args.url)
        result = add_related_work(client, args.version_id, payload, not args.allow_duplicate)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0

    if args.command == 'batch':
        results = []
        for payload in load_batch(args.file):
            results.append(add_related_work(client, args.version_id, payload, not args.allow_duplicate))
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0

    raise SystemExit(f'Unsupported command: {args.command}')


if __name__ == '__main__':
    sys.exit(main())
