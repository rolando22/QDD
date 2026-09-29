#!/usr/bin/env python3
"""Create one synthetic non-Prod PNR without crossing the payment boundary."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Callable
from urllib.parse import quote, urljoin, urlparse


SCRIPT_ROOT = Path(__file__).resolve().parent
PACKAGE_ROOT = SCRIPT_ROOT.parent
MAX_POLL_ATTEMPTS = 30
MIN_POLL_INTERVAL_SECONDS = 0.5
MAX_POLL_WINDOW_SECONDS = 120.0
TERMINAL_PAYMENT_STATUSES = {'CANCELLED', 'EXPIRED', 'FAILED'}

CL_AIRPORTS = {
    'SCL',
    'ANF',
    'ARI',
    'BBA',
    'CCP',
    'CJC',
    'CMQ',
    'CPO',
    'ESR',
    'GXQ',
    'IPC',
    'IQQ',
    'KNA',
    'LSC',
    'LSQ',
    'MHC',
    'PMC',
    'PNT',
    'PUQ',
    'TLX',
    'TNM',
    'WPU',
    'YAI',
    'ZAL',
    'ZCO',
    'ZOS',
}

API_KEY_ENV_NAMES = {
    'farequoting': 'FAREQUOTING_API_KEY',
    'registryCreate': 'REGISTRY_CREATE_API_KEY',
    'registrySeats': 'REGISTRY_SEATS_API_KEY',
    'registryPassengers': 'REGISTRY_PASSENGERS_API_KEY',
    'registryPayment': 'REGISTRY_PAYMENT_API_KEY',
}

GITLAB_API_KEY_SOURCES = {
    'farequoting': ('48582467', 'VUE_APP_FAREQUOTING_SUSCRIPTION_KEY'),
    'registryCreate': ('48582467', 'VUE_APP_REGISTRY_SUSCRIPTION_KEY'),
    'registrySeats': ('54655193', 'VUE_APP_API_MANAGEMENT_SUBSCRIPTION_KEY'),
    'registryPassengers': ('48172866', 'VUE_APP_API_SKYAIRLINE_SUBSCRIPTION_KEY'),
    'registryPayment': ('51525388', 'VUE_APP_API_SKYAIRLINE_SUBSCRIPTION_KEY'),
}

GITLAB_CONFIG_FILES = {
    'QA': '.env.qa',
    'STAGE': '.env.stage',
}

PRODUCTION_HOSTS = {
    'api.skyairline.com',
    'skyairline.com',
    'www.skyairline.com',
}
PRODUCTION_LABELS = {'prod', 'production', 'prd'}
PRODUCTION_LABEL_RE = re.compile(r'^(?:prod(?:uction)?|prd)(?:\d+)?$')


@dataclass(frozen=True)
class SearchParams:
    origin: str
    destination: str
    departure_date: str
    return_date: str | None
    passengers: dict[str, int]
    cabin_class: str
    flight_type: str


@dataclass(frozen=True)
class PassengerData:
    first_name: str
    last_name: str
    document_number: str
    document_type: str
    raw_document_type: str
    nationality: str
    date_of_birth: str
    gender: str
    email: str
    phone_area_code: str
    phone_number: str
    country: str


@dataclass(frozen=True)
class EnvironmentConfig:
    env: str
    base_url: str
    allowed_hosts: frozenset[str]
    registry_direct_base_url: str
    registry_direct_allowed_hosts: frozenset[str]
    api_keys: dict[str, str | None]
    turnstile_token: str | None
    homemarket: str
    channel: str
    point_of_sale: str

    def missing_secrets(self, required_slots: set[str] | None = None) -> list[str]:
        slots = required_slots or set(self.api_keys)
        return [name for name in self.api_keys if name in slots and not self.api_keys.get(name)]

    def readiness_summary(self) -> dict[str, Any]:
        return {
            'env': self.env,
            'baseUrl': self.base_url,
            'allowedHostCount': len(self.allowed_hosts),
            'registryDirectBaseUrl': self.registry_direct_base_url,
            'registryDirectAllowedHostCount': len(self.registry_direct_allowed_hosts),
            'homemarket': self.homemarket,
            'channel': self.channel,
            'pointOfSale': self.point_of_sale,
            'apiKeys': {
                name: '<set>' if value else '<missing>' for name, value in self.api_keys.items()
            },
            'turnstileToken': '<set>' if self.turnstile_token else '<missing>',
        }


def parse_env_text(text: str, source: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('export '):
            line = line.removeprefix('export ').lstrip()
        if '=' not in line:
            raise ValueError(f'Invalid configuration line {line_number} in {source}')
        key, value = line.split('=', 1)
        key = key.strip()
        if not re.fullmatch(r'[A-Z][A-Z0-9_]*', key):
            raise ValueError(f'Invalid configuration key on line {line_number} in {source}')
        normalized = value.strip()
        if len(normalized) >= 2 and normalized[0] == normalized[-1] and normalized[0] in "'\"":
            normalized = normalized[1:-1]
        values[key] = normalized
    return values


def parse_env_file(path: Path) -> dict[str, str]:
    if not path.is_file():
        raise ValueError(f'Configuration file does not exist: {path}')
    return parse_env_text(path.read_text(encoding='utf-8'), str(path))


def discover_workspace_config() -> Path | None:
    candidates: list[Path] = []
    current = Path.cwd().resolve()
    for root in (current, *current.parents):
        candidates.append(root / '.sky-ai' / 'qdd.env')

    if len(PACKAGE_ROOT.parents) > 2:
        candidates.append(PACKAGE_ROOT.parents[2] / '.sky-ai' / 'qdd.env')

    seen: set[Path] = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        if candidate.is_file():
            return candidate
    return None


def source_defaults_path() -> Path | None:
    candidates: list[Path] = []
    if len(PACKAGE_ROOT.parents) > 2:
        candidates.append(PACKAGE_ROOT.parents[2] / '.env.defaults')
    if len(PACKAGE_ROOT.parents) > 1:
        candidates.append(PACKAGE_ROOT.parents[1] / 'config' / 'qdd.env.defaults')
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def load_settings(config_path: str | None) -> dict[str, str]:
    values: dict[str, str] = {}
    defaults_path = source_defaults_path()
    if defaults_path is not None:
        values.update(parse_env_file(defaults_path))
    resolved_config = (
        Path(config_path).expanduser().resolve() if config_path else discover_workspace_config()
    )
    if resolved_config is not None:
        values.update(parse_env_file(resolved_config))
    values.update(
        {
            key: value
            for key, value in os.environ.items()
            if key.startswith('SKY_TEST_PNR_') and value.strip()
        }
    )
    return values


def setting_value(settings: dict[str, str], name: str) -> str | None:
    value = settings.get(name)
    return value.strip() if value and value.strip() else None


def env_value(settings: dict[str, str], env: str, name: str) -> str | None:
    return setting_value(settings, f'SKY_TEST_PNR_{env}_{name}')


def read_local_secret(path_text: str) -> str:
    path = Path(path_text).expanduser().resolve()
    if not path.is_file():
        raise ValueError(f'Turnstile token file does not exist: {path}')
    if path.stat().st_size > 8192:
        raise ValueError('Turnstile token file is unexpectedly large')
    value = path.read_text(encoding='utf-8').strip()
    if not value or '\n' in value or '\r' in value:
        raise ValueError('Turnstile token file must contain exactly one non-empty token')
    return value


def validate_registry_id(value: str) -> str:
    normalized = value.strip().lower()
    if not re.fullmatch(r'[a-f0-9]{24}', normalized):
        raise ValueError('resume_registry_id must be a 24-character hexadecimal registry id')
    return normalized


def resolve_gitlab_api_keys(
    api_keys: dict[str, str | None],
    env: str,
    *,
    required_slots: set[str] | None = None,
    runner: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
) -> dict[str, str | None]:
    slots = required_slots or set(api_keys)
    missing = [name for name in api_keys if name in slots and not api_keys.get(name)]
    if not missing:
        return dict(api_keys)
    if shutil.which('glab') is None:
        raise ValueError(
            'Missing PNR API subscriptions and GitLab CLI is unavailable. '
            'Provide <workspace>/.sky-ai/qdd.env or install and authenticate glab.'
        )

    config_file = GITLAB_CONFIG_FILES.get(env)
    if not config_file:
        raise ValueError(f'GitLab configuration resolution is unsupported for {env}')

    resolved = dict(api_keys)
    documents: dict[str, dict[str, str]] = {}
    for slot in missing:
        project_id, variable_name = GITLAB_API_KEY_SOURCES[slot]
        if project_id not in documents:
            encoded_file = quote(config_file, safe='')
            endpoint = (
                f'projects/{project_id}/repository/files/{encoded_file}/raw?ref=main'
            )
            try:
                result = runner(
                    ['glab', 'api', endpoint],
                    capture_output=True,
                    text=True,
                    timeout=20,
                    check=False,
                )
            except (OSError, subprocess.SubprocessError) as exc:
                raise ValueError(
                    f'GitLab configuration lookup failed for project {project_id}; '
                    'authenticate glab and verify repository access.'
                ) from exc
            if result.returncode != 0:
                details = (result.stderr or result.stdout).strip()
                detail_suffix = f' Details: {details}' if details else ''
                raise ValueError(
                    f'GitLab configuration lookup failed for project {project_id}; '
                    f'authenticate glab and verify repository access.{detail_suffix}'
                )
            try:
                documents[project_id] = parse_env_text(
                    result.stdout,
                    f'GitLab project {project_id} {config_file}',
                )
            except ValueError as exc:
                raise ValueError(
                    f'GitLab configuration from project {project_id} is invalid or unreadable.'
                ) from exc

        resolved[slot] = setting_value(documents[project_id], variable_name)

    still_missing = [name for name, value in resolved.items() if not value]
    if still_missing:
        raise ValueError(
            'Current GitLab configuration does not contain required PNR subscriptions: '
            + ', '.join(still_missing)
        )
    return resolved


def required_api_key_slots(passenger_mode: str, resume_registry_id: str | None) -> set[str]:
    slots = {'registryPayment'}
    if not resume_registry_id:
        slots.update({'farequoting', 'registryCreate', 'registrySeats'})
    if passenger_mode == 'turnstile-v1':
        slots.add('registryPassengers')
    return slots


def parse_allowed_hosts(raw: str | None) -> frozenset[str]:
    if not raw:
        return frozenset()

    hosts: set[str] = set()
    for item in raw.split(','):
        candidate = item.strip().lower().rstrip('.')
        if not candidate:
            continue
        if '://' in candidate or '/' in candidate or ':' in candidate:
            raise ValueError('Allowed hosts must be comma-separated hostnames without scheme or port')
        hosts.add(candidate)
    return frozenset(hosts)


def is_production_host(host: str) -> bool:
    normalized = host.lower().rstrip('.')
    if normalized in PRODUCTION_HOSTS:
        return True
    labels = set(normalized.split('.'))
    labels.update(normalized.replace('.', '-').split('-'))
    return bool(labels & PRODUCTION_LABELS) or any(
        PRODUCTION_LABEL_RE.fullmatch(label) for label in labels
    )


def validate_environment(config: EnvironmentConfig) -> None:
    if config.env not in {'QA', 'TSTS', 'STAGE'}:
        raise ValueError('Only QA, TSTS, and STAGE are allowed')

    parsed = urlparse(config.base_url)
    if parsed.scheme != 'https':
        raise ValueError('Base URL must use HTTPS')
    if not parsed.hostname:
        raise ValueError('Base URL must include a hostname')
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError('Base URL must not contain credentials, query, or fragment')
    if parsed.path not in {'', '/'}:
        raise ValueError('Base URL must not contain an API path')

    host = parsed.hostname.lower().rstrip('.')
    if is_production_host(host):
        raise ValueError('Production-looking hosts are forbidden')
    if not config.allowed_hosts:
        raise ValueError(f'{config.env} host allowlist is required')
    if host not in config.allowed_hosts:
        raise ValueError(f'Base URL host is not allowlisted for {config.env}')
    direct = urlparse(config.registry_direct_base_url)
    if direct.scheme != 'https' or not direct.hostname:
        raise ValueError('Registry direct base URL must be an HTTPS origin')
    if direct.username or direct.password or direct.query or direct.fragment:
        raise ValueError('Registry direct base URL must not contain credentials, query, or fragment')
    if direct.path not in {'', '/'}:
        raise ValueError('Registry direct base URL must not contain an API path')
    direct_host = direct.hostname.lower().rstrip('.')
    if is_production_host(direct_host):
        raise ValueError('Production-looking registry direct hosts are forbidden')
    if direct_host not in config.registry_direct_allowed_hosts:
        raise ValueError(f'Registry direct base URL host is not allowlisted for {config.env}')
    missing_defaults = [
        name
        for name, value in (
            ('SKY_TEST_PNR_DEFAULT_HOMEMARKET', config.homemarket),
            ('SKY_TEST_PNR_DEFAULT_CHANNEL', config.channel),
            ('SKY_TEST_PNR_DEFAULT_POINT_OF_SALE', config.point_of_sale),
        )
        if not value
    ]
    if missing_defaults:
        raise ValueError(f'Missing required configuration: {", ".join(missing_defaults)}')


def parse_iso_date(value: str, field: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f'{field} must use YYYY-MM-DD') from exc


def validate_inputs(
    search: SearchParams,
    passenger: PassengerData,
    *,
    today: date | None = None,
    payment_intent: bool = False,
) -> None:
    current_date = today or date.today()
    departure = parse_iso_date(search.departure_date, 'departure_date')
    if departure <= current_date:
        raise ValueError('departure_date must be in the future')
    if payment_intent and departure <= current_date + timedelta(days=15):
        raise ValueError('paid PNR departure_date must be more than 15 days from today')

    if search.flight_type == 'RT':
        if not search.return_date:
            raise ValueError('return_date is required for RT')
        return_date = parse_iso_date(search.return_date, 'return_date')
        if return_date < departure:
            raise ValueError('return_date must be on or after departure_date')
    elif search.return_date:
        raise ValueError('return_date is not allowed for OW')

    if len(search.origin) != 3 or len(search.destination) != 3:
        raise ValueError('origin and destination must be three-letter IATA codes')
    if search.origin == search.destination:
        raise ValueError('origin and destination must differ')

    if set(search.passengers) != {'ADT', 'CHD', 'INF'}:
        raise ValueError('passengers must define ADT, CHD, and INF counts')
    if any(not isinstance(count, int) or count < 0 for count in search.passengers.values()):
        raise ValueError('passenger counts must be non-negative integers')
    if search.passengers['ADT'] < 1:
        raise ValueError('at least one ADT passenger is required')
    if search.passengers['INF'] > search.passengers['ADT']:
        raise ValueError('INF count cannot exceed ADT count')

    birth_date = parse_iso_date(passenger.date_of_birth, 'date_of_birth')
    if birth_date >= current_date:
        raise ValueError('date_of_birth must be in the past')
    if passenger.email.lower() != 'qa.pnr@example.com':
        raise ValueError('Synthetic contact email must be qa.pnr@example.com')


def is_domestic_route(origin: str, destination: str) -> bool:
    return origin.upper() in CL_AIRPORTS and destination.upper() in CL_AIRPORTS


def build_search_payload(search: SearchParams, point_of_sale: str) -> dict[str, Any]:
    itinerary_parts: list[dict[str, Any]] = [
        {
            'origin': {'code': search.origin, 'useNearbyLocations': False},
            'destination': {'code': search.destination, 'useNearbyLocations': False},
            'departureDate': {'date': search.departure_date},
            'selectedOfferRef': None,
            'plusMinusDays': None,
        }
    ]
    if search.flight_type == 'RT':
        itinerary_parts.append(
            {
                'origin': {'code': search.destination, 'useNearbyLocations': False},
                'destination': {'code': search.origin, 'useNearbyLocations': False},
                'departureDate': {'date': search.return_date},
                'selectedOfferRef': None,
                'plusMinusDays': None,
            }
        )

    return {
        'cabinClass': search.cabin_class,
        'currency': None,
        'awardBooking': False,
        'pointOfSale': point_of_sale,
        'searchType': 'BRANDED',
        'itineraryParts': itinerary_parts,
        'passengers': {**search.passengers, 'PET': 0},
        'trendIndicator': None,
        'preferredOperatingCarrier': None,
    }


def _find_cheapest_fare(
    part_data: list[dict[str, Any]],
    index: int,
) -> tuple[dict[str, Any], dict[str, Any]]:
    cheapest_flight: dict[str, Any] | None = None
    cheapest_fare: dict[str, Any] | None = None
    cheapest_price = float('inf')
    if not isinstance(part_data, list) or not part_data:
        raise ValueError(f'No flights for itinerary part {index}')

    for flight in part_data:
        if not isinstance(flight, dict):
            continue
        for fare in flight.get('fares') or []:
            price = ((fare.get('total') or {}).get('amount')) if isinstance(fare, dict) else None
            if isinstance(price, (int, float)) and price < cheapest_price:
                cheapest_price = price
                cheapest_flight = flight
                cheapest_fare = fare

    if not cheapest_flight or not cheapest_fare:
        raise ValueError(f'No valid fare for itinerary part {index}')
    return cheapest_flight, cheapest_fare


def extract_cheapest_bundle(data: dict[str, Any], search: SearchParams) -> dict[str, Any]:
    itinerary_parts = data.get('itineraryParts')
    if not isinstance(itinerary_parts, list) or not itinerary_parts:
        raise ValueError('No itineraryParts in search response')

    part_configs: list[dict[str, Any]] = [
        {
            'origin': search.origin,
            'destination': search.destination,
            'isReturn': False,
        }
    ]
    if search.flight_type == 'RT':
        part_configs.append(
            {
                'origin': search.destination,
                'destination': search.origin,
                'isReturn': True,
            }
        )

    bundle_selected: list[dict[str, Any]] = []
    for index, part_config in enumerate(part_configs):
        if index >= len(itinerary_parts):
            raise ValueError(f'No data for itinerary part {index}')
        cheapest_flight, cheapest_fare = _find_cheapest_fare(itinerary_parts[index], index)
        bundle_selected.append(
            {
                'queryParams': {
                    'origin': search.origin,
                    'destination': search.destination,
                    'departureDate': search.departure_date,
                    'arrivalDate': search.return_date,
                    'flightType': search.flight_type,
                    'ADT': str(search.passengers['ADT']),
                    'CHD': str(search.passengers['CHD']),
                    'INF': str(search.passengers['INF']),
                },
                'segmentInfo': {
                    'segments': cheapest_flight.get('segments', []),
                    'fare': {
                        'fareBasis': cheapest_fare.get('fareBasis'),
                        'shoppingBasketHashCode': cheapest_fare.get('shoppingBasketHashCode'),
                        'brandId': cheapest_fare.get('brandId'),
                        'priceByPassengerTypes': cheapest_fare.get('priceByPassengerTypes'),
                        'total': cheapest_fare.get('total'),
                        'totalWithoutDiscount': cheapest_fare.get('totalWithoutDiscount') or {},
                        'status': cheapest_fare.get('status', True),
                    },
                    'info': {
                        'type': search.flight_type,
                        'isReturn': part_config['isReturn'],
                        'iatas': f"{part_config['origin']}-{part_config['destination']}",
                        'refs': '',
                        'connection': {
                            'stops': cheapest_flight.get('stops', 0),
                            'connectionInformations': (
                                cheapest_flight.get('connectionInformations') or []
                            ),
                            'totalDuration': cheapest_flight.get('totalDuration', 0),
                        },
                    },
                },
                'seatsRemaining': cheapest_flight.get('seatsRemaining'),
            }
        )

    return {
        'corpoDetail': {},
        'domesticFlight': is_domestic_route(search.origin, search.destination),
        'bundleSelected': bundle_selected,
    }


def _synthetic_birth_date(passenger_type: str, *, today: date | None = None) -> str:
    current_date = today or date.today()
    age = {'ADT': 30, 'CHD': 8, 'INF': 1}[passenger_type]
    return date(current_date.year - age, 1, 15).isoformat()


def _synthetic_first_name(base_name: str, passenger_index: int) -> str:
    if passenger_index == 1:
        return base_name
    suffix = chr(ord('A') + ((passenger_index - 1) % 26))
    return f'{base_name}{suffix}'


def build_passengers_payload(
    passenger: PassengerData,
    passenger_counts: dict[str, int],
) -> dict[str, Any]:
    phone = {'areaCode': passenger.phone_area_code, 'number': passenger.phone_number}
    passengers: list[dict[str, Any]] = []
    passenger_index = 1
    for passenger_type in ('ADT', 'CHD', 'INF'):
        for type_index in range(1, passenger_counts[passenger_type] + 1):
            document_number = f'{passenger.document_number}-{passenger_index:02d}'
            passengers.append(
                {
                    'passengerIndex': passenger_index,
                    'orderManager': passenger_index == 1,
                    'passengerDetails': {
                        'firstName': _synthetic_first_name(passenger.first_name, passenger_index),
                        'lastName': passenger.last_name,
                    },
                    'documentInfo': {
                        'documentNumber': document_number,
                        'documentType': passenger.document_type,
                        'nationality': passenger.nationality,
                        'issuingCountry': passenger.nationality,
                        'rawDocumentType': passenger.raw_document_type,
                    },
                    'passengerInfo': {
                        'dateOfBirth': (
                            passenger.date_of_birth
                            if passenger_type == 'ADT' and type_index == 1
                            else _synthetic_birth_date(passenger_type)
                        ),
                        'gender': passenger.gender,
                        'type': passenger_type,
                        'emails': [passenger.email],
                        'phones': [phone],
                        'country': passenger.country,
                    },
                    'visaInfo': {'documentNumber': document_number},
                    'preferences': None,
                }
            )
            passenger_index += 1
    return {
        'passengers': passengers,
        'contact': {
            'firstName': passenger.first_name,
            'lastName': passenger.last_name,
            'emails': [passenger.email],
            'phones': [phone],
            'documentNumber': passenger.document_number,
            'documentType': passenger.document_type,
            'rawDocumentType': passenger.raw_document_type,
        },
    }


def extract_pnr(payment_json: dict[str, Any]) -> tuple[str, str | None]:
    status = (
        ((payment_json.get('registryStatus') or {}).get('lastStatusValue'))
        or payment_json.get('status')
        or 'UNKNOWN'
    )
    if status != 'PAYMENT_PENDING':
        return status, None
    return (
        status,
        payment_json.get('pnr')
        or ((payment_json.get('paymentDetails') or {}).get('pnr'))
        or payment_json.get('bookingReference'),
    )


class RejectRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Prevent credentials from following redirects to another origin."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RuntimeError('HTTP redirects are forbidden for credentialed PNR requests')


def secure_urlopen(request: urllib.request.Request, *, timeout: int):
    return urllib.request.build_opener(RejectRedirectHandler()).open(request, timeout=timeout)


class SkyApiClient:
    def __init__(
        self,
        config: EnvironmentConfig,
        timeout: int = 60,
        opener: Callable[..., Any] | None = None,
    ):
        self.config = config
        self.timeout = timeout
        self.opener = opener or secure_urlopen

    def request(
        self,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        credential_slot: str | None = 'farequoting',
        *,
        base_url: str | None = None,
        allowed_hosts: frozenset[str] | None = None,
    ) -> dict[str, Any]:
        subscription_value = self.config.api_keys.get(credential_slot) if credential_slot else None
        if credential_slot and not subscription_value:
            raise ValueError(f'Missing API key: {credential_slot}')

        request_base_url = base_url or self.config.base_url
        request_allowed_hosts = allowed_hosts or self.config.allowed_hosts
        url = urljoin(request_base_url.rstrip('/') + '/', path.lstrip('/'))
        parsed_url = urlparse(url)
        base_host = urlparse(request_base_url).hostname
        request_host = parsed_url.hostname.lower().rstrip('.') if parsed_url.hostname else None
        if (
            parsed_url.scheme != 'https'
            or not request_host
            or request_host != base_host
            or request_host not in request_allowed_hosts
            or is_production_host(request_host)
        ):
            raise ValueError('Request URL escaped the validated non-production origin')
        payload = json.dumps(body).encode('utf-8') if body is not None else None
        request_headers: dict[str, str] = {
            'accept': 'application/json',
            'content-type': 'application/json',
            'user-agent': 'QDD-Sky/sky-create-test-pnr',
            **(headers or {}),
        }
        if subscription_value:
            request_headers['ocp-apim-subscription-key'] = subscription_value
        request = urllib.request.Request(url, data=payload, method=method, headers=request_headers)
        try:
            with self.opener(request, timeout=self.timeout) as response:
                response_body = response.read().decode('utf-8')
        except urllib.error.HTTPError as exc:
            response_body = exc.read().decode('utf-8', errors='replace')
            detail = f'; response body: {response_body}' if response_body else ''
            raise RuntimeError(
                f'HTTP {exc.code} {method} {path}{detail}'
            ) from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f'Network error during {method} {path}') from exc

        if not response_body:
            return {}
        try:
            decoded = json.loads(response_body)
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f'Non-JSON response from {method} {path}; response body: {response_body}'
            ) from exc
        if not isinstance(decoded, dict):
            raise RuntimeError(f'Unexpected response shape from {method} {path}')
        return decoded


class FlowExecutionError(RuntimeError):
    """Flow failure that preserves the case-relevant partial state."""

    def __init__(
        self,
        message: str,
        *,
        registry_id: str,
        completed_calls: list[str],
        last_status: str,
    ):
        super().__init__(message)
        self.registry_id = registry_id
        self.completed_calls = completed_calls
        self.last_status = last_status

    def payload(self) -> dict[str, Any]:
        return {
            'status': 'BLOCKED',
            'error': str(self),
            'partialState': {
                'registryId': self.registry_id,
                'lastStatus': self.last_status,
                'completedCalls': self.completed_calls,
                'paymentPerformed': False,
            },
        }


def run_flow(
    config: EnvironmentConfig,
    search: SearchParams,
    passenger: PassengerData,
    max_attempts: int,
    poll_interval: float,
    *,
    passenger_mode: str = 'direct-v2',
    resume_registry_id: str | None = None,
    client: Any | None = None,
    sleeper: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    if passenger_mode not in {'direct-v2', 'turnstile-v1'}:
        raise ValueError('passenger_mode must be direct-v2 or turnstile-v1')
    if passenger_mode == 'turnstile-v1' and not config.turnstile_token:
        raise ValueError(
            'A fresh Turnstile token is required before execution. Provide '
            '--turnstile-token-file or SKY_TEST_PNR_<ENV>_TURNSTILE_TOKEN.'
        )
    api_client = client or SkyApiClient(config)
    calls: list[str] = []

    if resume_registry_id:
        registry_id = validate_registry_id(resume_registry_id)
    else:
        flight_data = api_client.request(
            'POST',
            '/farequoting/v1/search/flight?stage=IS',
            build_search_payload(search, config.point_of_sale),
            headers={'homemarket': config.homemarket, 'channel': 'WEB'},
            credential_slot='farequoting',
        )
        calls.append('POST /farequoting/v1/search/flight?stage=IS')

        registry_response = api_client.request(
            'POST',
            '/registry-manager/v1/registry/create',
            extract_cheapest_bundle(flight_data, search),
            headers={
                'homemarket': config.homemarket,
                'channel': config.channel,
                'pointofsale': config.point_of_sale,
                'hash': str(flight_data.get('hash') or ''),
            },
            credential_slot='registryCreate',
        )
        calls.append('POST /registry-manager/v1/registry/create')
        registry_id = registry_response.get('registryId')
        if not registry_id:
            raise RuntimeError(
                'Registry response did not include registryId; response body: '
                f'{json.dumps(registry_response, ensure_ascii=False, sort_keys=True)}'
            )

    payment_status = 'NOT_POLLED'
    pnr: str | None = None
    attempts = 0
    should_update_passengers = True
    try:
        if resume_registry_id:
            payment_response = api_client.request(
                'GET',
                f'/registry-manager/v1/registry/{registry_id}/payment',
                headers={
                    'homemarket': config.homemarket,
                    'pointofsale': config.point_of_sale,
                },
                credential_slot='registryPayment',
            )
            calls.append('GET /registry-manager/v1/registry/{registryId}/payment')
            attempts = 1
            payment_status, pnr = extract_pnr(payment_response)
            if pnr or payment_status in TERMINAL_PAYMENT_STATUSES:
                return {
                    'environment': config.env,
                    'route': f'{search.origin}-{search.destination}',
                    'departureDate': search.departure_date,
                    'returnDate': search.return_date,
                    'registryId': registry_id,
                    'pnr': pnr,
                    'terminalStatus': payment_status if pnr else f'NO_PNR_{payment_status}',
                    'pollAttempts': attempts,
                    'callsMade': calls,
                    'paymentPerformed': False,
                }
            should_update_passengers = payment_status == 'NONE'

        if not resume_registry_id:
            api_client.request(
                'PUT',
                f'/registry-manager/v1/registry/{registry_id}/update-seats',
                {'seats': []},
                headers={
                    'homemarket': config.homemarket,
                    'pointofsale': config.point_of_sale,
                    'hashseat': 'skip',
                },
                credential_slot='registrySeats',
            )
            calls.append('PUT /registry-manager/v1/registry/{registryId}/update-seats')

        if should_update_passengers:
            passenger_headers = {
                'homemarket': config.homemarket,
                'pointofsale': config.point_of_sale,
                'channel': config.channel,
            }
            if passenger_mode == 'direct-v2':
                api_client.request(
                    'PATCH',
                    f'/v2/registry/{registry_id}/update-passengers',
                    build_passengers_payload(passenger, search.passengers),
                    headers=passenger_headers,
                    credential_slot=None,
                    base_url=config.registry_direct_base_url,
                    allowed_hosts=config.registry_direct_allowed_hosts,
                )
                calls.append('PATCH direct /v2/registry/{registryId}/update-passengers')
            else:
                api_client.request(
                    'PATCH',
                    f'/registry-manager/v1/registry/{registry_id}/update-passengers',
                    build_passengers_payload(passenger, search.passengers),
                    headers={
                        **passenger_headers,
                        'x-turnstile-token': config.turnstile_token or '',
                    },
                    credential_slot='registryPassengers',
                )
                calls.append('PATCH /registry-manager/v1/registry/{registryId}/update-passengers')

        for attempts in range(1, max_attempts + 1):
            payment_response = api_client.request(
                'GET',
                f'/registry-manager/v1/registry/{registry_id}/payment',
                headers={
                    'homemarket': config.homemarket,
                    'pointofsale': config.point_of_sale,
                },
                credential_slot='registryPayment',
            )
            calls.append('GET /registry-manager/v1/registry/{registryId}/payment')
            payment_status, pnr = extract_pnr(payment_response)
            if pnr or payment_status in TERMINAL_PAYMENT_STATUSES:
                break
            if attempts < max_attempts:
                sleeper(poll_interval)
    except (RuntimeError, ValueError) as exc:
        raise FlowExecutionError(
            str(exc),
            registry_id=str(registry_id),
            completed_calls=list(calls),
            last_status=payment_status,
        ) from exc

    return {
        'environment': config.env,
        'route': f'{search.origin}-{search.destination}',
        'departureDate': search.departure_date,
        'returnDate': search.return_date,
        'registryId': registry_id,
        'pnr': pnr,
        'terminalStatus': payment_status if pnr else f'NO_PNR_{payment_status}',
        'pollAttempts': attempts,
        'callsMade': calls,
        'paymentPerformed': False,
    }


def load_config(args: argparse.Namespace) -> EnvironmentConfig:
    env = args.env.upper()
    settings = load_settings(args.config)
    api_keys = {
        name: env_value(settings, env, env_name)
        for name, env_name in API_KEY_ENV_NAMES.items()
    }
    required_slots = required_api_key_slots(args.passenger_mode, args.resume_registry_id)
    if (args.execute or args.resolve_config) and any(
        not api_keys.get(name) for name in required_slots
    ):
        api_keys = resolve_gitlab_api_keys(
            api_keys,
            env,
            required_slots=required_slots,
        )
    config = EnvironmentConfig(
        env=env,
        base_url=env_value(settings, env, 'BASE_URL') or '',
        allowed_hosts=parse_allowed_hosts(env_value(settings, env, 'ALLOWED_HOSTS')),
        registry_direct_base_url=env_value(settings, env, 'REGISTRY_DIRECT_BASE_URL') or '',
        registry_direct_allowed_hosts=parse_allowed_hosts(
            env_value(settings, env, 'REGISTRY_DIRECT_ALLOWED_HOSTS')
        ),
        api_keys=api_keys,
        turnstile_token=(
            read_local_secret(args.turnstile_token_file)
            if args.turnstile_token_file
            else env_value(settings, env, 'TURNSTILE_TOKEN')
        ),
        homemarket=args.homemarket
        or setting_value(settings, 'SKY_TEST_PNR_DEFAULT_HOMEMARKET')
        or '',
        channel=args.channel
        or setting_value(settings, 'SKY_TEST_PNR_DEFAULT_CHANNEL')
        or '',
        point_of_sale=args.point_of_sale
        or setting_value(settings, 'SKY_TEST_PNR_DEFAULT_POINT_OF_SALE')
        or '',
    )
    validate_environment(config)
    return config


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description='Create one controlled synthetic Sky QA/TSTS/Stage reservation and stop before payment.'
    )
    parser.add_argument('--env', choices=['QA', 'TSTS', 'STAGE'], required=True)
    parser.add_argument(
        '--payment-intent',
        action='store_true',
        help='Validate the >15-day travel rule for a paid PNR; payment remains a separate browser step.',
    )
    parser.add_argument(
        '--config',
        help=(
            'Path to the workspace .sky-ai/qdd.env file. When omitted, discover it from the '
            'current workspace. Runtime variables override the file.'
        ),
    )
    parser.add_argument(
        '--resolve-config',
        action='store_true',
        help=(
            'Resolve missing API subscriptions in memory through authenticated glab. '
            '--execute enables this automatically.'
        ),
    )
    parser.add_argument(
        '--execute',
        action='store_true',
        help='Call endpoints. Without this flag, emit a non-network dry-run with synthetic test data.',
    )
    parser.add_argument(
        '--turnstile-token-file',
        help=(
            'Path to a local file containing one fresh Turnstile token. '
            'The explicit file overrides SKY_TEST_PNR_<ENV>_TURNSTILE_TOKEN.'
        ),
    )
    parser.add_argument(
        '--passenger-mode',
        choices=['direct-v2', 'turnstile-v1'],
        default='direct-v2',
        help=(
            'Passenger update transport. direct-v2 is automatic and bypasses APIM without '
            'bypassing anti-bot controls; turnstile-v1 is the browser-token fallback.'
        ),
    )
    parser.add_argument(
        '--resume-registry-id',
        help=(
            'Resume a previously created 24-character registry id. Skips flight search, '
            'registry creation, and seat update.'
        ),
    )
    parser.add_argument('--origin', required=True)
    parser.add_argument('--destination', required=True)
    parser.add_argument('--departure-date', required=True)
    parser.add_argument('--return-date')
    parser.add_argument('--flight-type', choices=['OW', 'RT'], default='RT')
    parser.add_argument('--adt', type=int, default=1)
    parser.add_argument('--chd', type=int, default=0)
    parser.add_argument('--inf', type=int, default=0)
    parser.add_argument('--cabin-class', default='Economy')
    parser.add_argument('--homemarket')
    parser.add_argument('--channel')
    parser.add_argument('--point-of-sale')
    parser.add_argument('--max-attempts', type=int, default=15)
    parser.add_argument('--poll-interval', type=float, default=2.0)
    return parser


def build_inputs(args: argparse.Namespace) -> tuple[SearchParams, PassengerData]:
    search = SearchParams(
        origin=args.origin.upper(),
        destination=args.destination.upper(),
        departure_date=args.departure_date,
        return_date=args.return_date,
        passengers={'ADT': args.adt, 'CHD': args.chd, 'INF': args.inf},
        cabin_class=args.cabin_class,
        flight_type=args.flight_type,
    )
    passenger = PassengerData(
        first_name='QATEST',
        last_name='SYNTHETIC',
        document_number='TEST000001',
        document_type='P',
        raw_document_type='PASSPORT',
        nationality='CL',
        date_of_birth='1990-03-15',
        gender='MALE',
        email='qa.pnr@example.com',
        phone_area_code='56',
        phone_number='900000000',
        country='CL',
    )
    return search, passenger


def dry_run_output(
    config: EnvironmentConfig,
    search: SearchParams,
    passenger: PassengerData,
    resume_registry_id: str | None = None,
    passenger_mode: str = 'direct-v2',
) -> dict[str, Any]:
    passenger_endpoint = (
        'PATCH direct /v2/registry/{registryId}/update-passengers'
        if passenger_mode == 'direct-v2'
        else 'PATCH /registry-manager/v1/registry/{registryId}/update-passengers'
    )
    endpoint_plan = [
        passenger_endpoint,
        'GET /registry-manager/v1/registry/{registryId}/payment',
    ]
    if not resume_registry_id:
        endpoint_plan = [
            'POST /farequoting/v1/search/flight?stage=IS',
            'POST /registry-manager/v1/registry/create',
            'PUT /registry-manager/v1/registry/{registryId}/update-seats',
            *endpoint_plan,
        ]
    return {
        'mode': 'dry-run',
        'packageRoot': str(PACKAGE_ROOT),
        'config': config.readiness_summary(),
        'missingSecrets': config.missing_secrets(
            required_api_key_slots(passenger_mode, resume_registry_id)
        ),
        'search': {
            'origin': search.origin,
            'destination': search.destination,
            'departureDate': search.departure_date,
            'returnDate': search.return_date,
            'flightType': search.flight_type,
            'passengers': search.passengers,
        },
        'passenger': build_passengers_payload(passenger, search.passengers),
        'resumeRegistryId': resume_registry_id,
        'passengerMode': passenger_mode,
        'endpointPlan': endpoint_plan,
        'paymentPerformed': False,
    }


def main(argv: list[str] | None = None) -> int:
    try:
        args = build_arg_parser().parse_args(argv)
        if not 1 <= args.max_attempts <= MAX_POLL_ATTEMPTS:
            raise ValueError(f'max_attempts must be between 1 and {MAX_POLL_ATTEMPTS}')
        if args.poll_interval < MIN_POLL_INTERVAL_SECONDS:
            raise ValueError(
                f'poll_interval must be at least {MIN_POLL_INTERVAL_SECONDS} seconds'
            )
        poll_window = max(0, args.max_attempts - 1) * args.poll_interval
        if poll_window > MAX_POLL_WINDOW_SECONDS:
            raise ValueError(
                f'polling window cannot exceed {MAX_POLL_WINDOW_SECONDS} seconds'
            )

        config = load_config(args)
        search, passenger = build_inputs(args)
        validate_inputs(search, passenger, payment_intent=args.payment_intent)
        resume_registry_id = (
            validate_registry_id(args.resume_registry_id) if args.resume_registry_id else None
        )

        if not args.execute:
            print(
                json.dumps(
                    dry_run_output(config, search, passenger, resume_registry_id, args.passenger_mode),
                    indent=2,
                    sort_keys=True,
                )
            )
            return 0

        missing = config.missing_secrets(
            required_api_key_slots(args.passenger_mode, resume_registry_id)
        )
        if missing:
            raise ValueError(f'Missing required secrets: {", ".join(missing)}')
        if args.passenger_mode == 'turnstile-v1' and not config.turnstile_token:
            raise ValueError(
                'A fresh Turnstile token is required before execution. Provide '
                '--turnstile-token-file or SKY_TEST_PNR_<ENV>_TURNSTILE_TOKEN.'
            )

        result = run_flow(
            config,
            search,
            passenger,
            max_attempts=args.max_attempts,
            poll_interval=args.poll_interval,
            passenger_mode=args.passenger_mode,
            resume_registry_id=resume_registry_id,
        )
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result['pnr'] else 3
    except FlowExecutionError as exc:
        print(json.dumps(exc.payload(), indent=2, sort_keys=True), file=sys.stderr)
        return 2
    except (RuntimeError, ValueError) as exc:
        print(json.dumps({'status': 'BLOCKED', 'error': str(exc)}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
