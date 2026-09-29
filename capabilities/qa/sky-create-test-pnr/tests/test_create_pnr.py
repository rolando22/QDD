from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
from datetime import date, timedelta
from pathlib import Path
from unittest import mock


SCRIPT_PATH = Path(__file__).resolve().parents[1] / 'scripts' / 'create_pnr.py'
SPEC = importlib.util.spec_from_file_location('qdd_create_pnr', SCRIPT_PATH)
assert SPEC and SPEC.loader
create_pnr = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = create_pnr
SPEC.loader.exec_module(create_pnr)


def environment_config(
    *,
    env: str = 'QA',
    base_url: str = 'https://qa-api.example.test',
    allowed_hosts: frozenset[str] = frozenset({'qa-api.example.test'}),
):
    return create_pnr.EnvironmentConfig(
        env=env,
        base_url=base_url,
        allowed_hosts=allowed_hosts,
        registry_direct_base_url='https://registry-direct.example.test',
        registry_direct_allowed_hosts=frozenset({'registry-direct.example.test'}),
        api_keys={name: 'secret-value' for name in create_pnr.API_KEY_ENV_NAMES},
        turnstile_token='fresh-turnstile-token',
        homemarket='CL',
        channel='retail',
        point_of_sale='CL',
    )


def valid_inputs(*, departure_days: int = 30, return_days: int | None = None):
    today = date(2030, 1, 1)
    departure = today + timedelta(days=departure_days)
    return_date = today + timedelta(days=return_days) if return_days is not None else None
    search = create_pnr.SearchParams(
        origin='SCL',
        destination='ANF',
        departure_date=departure.isoformat(),
        return_date=return_date.isoformat() if return_date else None,
        passengers={'ADT': 1, 'CHD': 0, 'INF': 0},
        cabin_class='Economy',
        flight_type='RT' if return_date else 'OW',
    )
    passenger = create_pnr.PassengerData(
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
    return today, search, passenger


class FakeClient:
    def __init__(self):
        self.calls = []

    def request(
        self,
        method,
        path,
        body=None,
        headers=None,
        credential_slot='farequoting',
        **kwargs,
    ):
        self.calls.append(
            {
                'method': method,
                'path': path,
                'body': body,
                'headers': headers,
                'credential_slot': credential_slot,
                **kwargs,
            }
        )
        if path.startswith('/farequoting/'):
            return {
                'hash': 'farequoting-hash',
                'itineraryParts': [
                    [
                        {
                            'segments': [{'flightNumber': '100'}],
                            'fares': [
                                {'brandId': 'PLUS', 'total': {'amount': 80}},
                                {'brandId': 'ZERO', 'total': {'amount': 40}},
                            ],
                        }
                    ]
                ]
            }
        if path == '/registry-manager/v1/registry/create':
            return {'registryId': 'registry-test-id'}
        if path.endswith('/payment'):
            return {'registryStatus': {'lastStatusValue': 'PAYMENT_PENDING'}, 'pnr': 'ABC123'}
        return {}


class FailingPassengerClient(FakeClient):
    def request(self, method, path, body=None, headers=None, credential_slot='farequoting', **kwargs):
        if path.endswith('/update-passengers'):
            raise RuntimeError('HTTP 400 PATCH update-passengers; response body: QA validation error')
        return super().request(method, path, body, headers, credential_slot, **kwargs)


class ResumeClient(FakeClient):
    def __init__(self):
        super().__init__()
        self.payment_requests = 0

    def request(self, method, path, body=None, headers=None, credential_slot='farequoting', **kwargs):
        if path.endswith('/payment'):
            self.calls.append(
                {
                    'method': method,
                    'path': path,
                    'body': body,
                    'headers': headers,
                    'credential_slot': credential_slot,
                    **kwargs,
                }
            )
            self.payment_requests += 1
            if self.payment_requests == 1:
                return {'registryStatus': {'lastStatusValue': 'NONE'}}
            return {'registryStatus': {'lastStatusValue': 'PAYMENT_PENDING'}, 'pnr': 'ABC123'}
        return super().request(method, path, body, headers, credential_slot, **kwargs)


class PendingResumeClient(ResumeClient):
    def request(self, method, path, body=None, headers=None, credential_slot='farequoting', **kwargs):
        if path.endswith('/payment'):
            self.calls.append(
                {
                    'method': method,
                    'path': path,
                    'body': body,
                    'headers': headers,
                    'credential_slot': credential_slot,
                    **kwargs,
                }
            )
            self.payment_requests += 1
            if self.payment_requests == 1:
                return {'registryStatus': {'lastStatusValue': 'PENDING'}}
            return {'registryStatus': {'lastStatusValue': 'PAYMENT_PENDING'}, 'pnr': 'ABC123'}
        return super().request(method, path, body, headers, credential_slot, **kwargs)


class EnvironmentSafetyTests(unittest.TestCase):
    def test_direct_mode_requires_only_the_subscriptions_it_calls(self):
        self.assertEqual(
            create_pnr.required_api_key_slots('direct-v2', None),
            {'farequoting', 'registryCreate', 'registrySeats', 'registryPayment'},
        )
        self.assertEqual(
            create_pnr.required_api_key_slots(
                'direct-v2',
                '6a99bf8a2ac7e8c6caef8b61',
            ),
            {'registryPayment'},
        )

    def test_turnstile_fallback_requires_passenger_subscription(self):
        self.assertIn(
            'registryPassengers',
            create_pnr.required_api_key_slots('turnstile-v1', None),
        )

    def test_package_root_is_derived_from_script_file(self):
        self.assertEqual(create_pnr.PACKAGE_ROOT, SCRIPT_PATH.resolve().parent.parent)

    def test_packaged_plugin_defaults_are_found_from_flat_skills_tree(self):
        with tempfile.TemporaryDirectory() as temporary:
            plugin_root = Path(temporary) / 'plugin'
            package_root = plugin_root / 'skills' / 'sky-create-test-pnr'
            defaults = plugin_root / 'config' / 'qdd.env.defaults'
            package_root.mkdir(parents=True)
            defaults.parent.mkdir(parents=True)
            defaults.write_text('SKY_TEST_PNR_DEFAULT_HOMEMARKET=CL\n', encoding='utf-8')

            with mock.patch.object(create_pnr, 'PACKAGE_ROOT', package_root):
                resolved = create_pnr.source_defaults_path()

        self.assertEqual(resolved, defaults)

    def test_cli_defaults_to_round_trip_without_literal_market_fallbacks(self):
        parser = create_pnr.build_arg_parser()
        args = parser.parse_args(
            [
                '--env',
                'QA',
                '--origin',
                'SCL',
                '--destination',
                'ANF',
                '--departure-date',
                '2030-02-01',
            ]
        )

        self.assertEqual(args.flight_type, 'RT')
        self.assertIsNone(args.homemarket)
        self.assertIsNone(args.channel)
        self.assertIsNone(args.point_of_sale)

    def test_environment_requires_exact_host_allowlist_match(self):
        config = environment_config(allowed_hosts=frozenset({'stage-api.example.test'}))

        with self.assertRaisesRegex(ValueError, 'not allowlisted for QA'):
            create_pnr.validate_environment(config)

    def test_tsts_requires_its_own_validated_hosts(self):
        config = environment_config(
            env='TSTS',
            base_url='https://tsts-api.example.test',
            allowed_hosts=frozenset({'tsts-api.example.test'}),
        )
        create_pnr.validate_environment(config)
        with self.assertRaisesRegex(ValueError, 'not allowlisted for TSTS'):
            create_pnr.validate_environment(
                environment_config(env='TSTS', base_url='https://qa-api.example.test',
                                   allowed_hosts=frozenset({'tsts-api.example.test'}))
            )

    def test_production_host_is_rejected_even_when_allowlisted(self):
        config = environment_config(
            base_url='https://api.skyairline.com',
            allowed_hosts=frozenset({'api.skyairline.com'}),
        )

        with self.assertRaisesRegex(ValueError, 'Production-looking'):
            create_pnr.validate_environment(config)

    def test_numbered_production_label_is_rejected(self):
        for host in ('api-prod1.example.test', 'production1.example.test', 'prd01.example.test'):
            with self.subTest(host=host), self.assertRaisesRegex(
                ValueError, 'Production-looking'
            ):
                create_pnr.validate_environment(
                    environment_config(
                        base_url=f'https://{host}',
                        allowed_hosts=frozenset({host}),
                    )
                )

    def test_base_url_must_be_https_without_embedded_path(self):
        with self.assertRaisesRegex(ValueError, 'HTTPS'):
            create_pnr.validate_environment(
                environment_config(base_url='http://qa-api.example.test')
            )
        with self.assertRaisesRegex(ValueError, 'API path'):
            create_pnr.validate_environment(
                environment_config(base_url='https://qa-api.example.test/v1')
            )

    def test_allowlist_entries_are_hostnames_not_urls(self):
        with self.assertRaisesRegex(ValueError, 'hostnames'):
            create_pnr.parse_allowed_hosts('https://qa-api.example.test')

    def test_workspace_config_is_explicit_and_runtime_values_win(self):
        with tempfile.TemporaryDirectory() as temporary:
            config_path = Path(temporary) / 'qdd.env'
            config_path.write_text(
                '\n'.join(
                    [
                        'SKY_TEST_PNR_QA_BASE_URL=https://file-api.example.test',
                        'SKY_TEST_PNR_QA_ALLOWED_HOSTS=file-api.example.test,runtime-api.example.test',
                        'SKY_TEST_PNR_QA_REGISTRY_DIRECT_BASE_URL=https://registry-direct.example.test',
                        'SKY_TEST_PNR_QA_REGISTRY_DIRECT_ALLOWED_HOSTS=registry-direct.example.test',
                        'SKY_TEST_PNR_DEFAULT_HOMEMARKET=PE',
                        'SKY_TEST_PNR_DEFAULT_CHANNEL=business',
                        'SKY_TEST_PNR_DEFAULT_POINT_OF_SALE=PE',
                    ]
                ),
                encoding='utf-8',
            )
            with mock.patch.object(
                create_pnr, 'source_defaults_path', return_value=None
            ), mock.patch.dict(
                os.environ,
                {'SKY_TEST_PNR_QA_BASE_URL': 'https://runtime-api.example.test'},
                clear=True,
            ):
                args = create_pnr.build_arg_parser().parse_args(
                    [
                        '--config',
                        str(config_path),
                        '--env',
                        'QA',
                        '--origin',
                        'LIM',
                        '--destination',
                        'SCL',
                        '--departure-date',
                        '2030-02-01',
                    ]
                )
                config = create_pnr.load_config(args)

        self.assertEqual(config.base_url, 'https://runtime-api.example.test')
        self.assertEqual(config.homemarket, 'PE')
        self.assertEqual(config.channel, 'business')
        self.assertEqual(config.point_of_sale, 'PE')

    def test_workspace_config_is_discovered_when_config_flag_is_omitted(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            config_path = workspace / '.sky-ai' / 'qdd.env'
            config_path.parent.mkdir()
            config_path.write_text(
                '\n'.join(
                    [
                        'SKY_TEST_PNR_QA_BASE_URL=https://qa-api.example.test',
                        'SKY_TEST_PNR_QA_ALLOWED_HOSTS=qa-api.example.test',
                        'SKY_TEST_PNR_QA_REGISTRY_DIRECT_BASE_URL=https://registry-direct.example.test',
                        'SKY_TEST_PNR_QA_REGISTRY_DIRECT_ALLOWED_HOSTS=registry-direct.example.test',
                        'SKY_TEST_PNR_DEFAULT_HOMEMARKET=CL',
                        'SKY_TEST_PNR_DEFAULT_CHANNEL=retail',
                        'SKY_TEST_PNR_DEFAULT_POINT_OF_SALE=CL',
                    ]
                ),
                encoding='utf-8',
            )
            with mock.patch.object(
                create_pnr, 'source_defaults_path', return_value=None
            ), mock.patch.object(create_pnr.Path, 'cwd', return_value=workspace), mock.patch.dict(
                os.environ, {}, clear=True
            ):
                settings = create_pnr.load_settings(None)

        self.assertEqual(
            settings['SKY_TEST_PNR_QA_BASE_URL'],
            'https://qa-api.example.test',
        )

    def test_turnstile_token_can_be_loaded_from_local_qdd_env(self):
        with tempfile.TemporaryDirectory() as temporary:
            config_path = Path(temporary) / 'qdd.env'
            config_path.write_text(
                '\n'.join(
                    [
                        'SKY_TEST_PNR_QA_BASE_URL=https://qa-api.example.test',
                        'SKY_TEST_PNR_QA_ALLOWED_HOSTS=qa-api.example.test',
                        'SKY_TEST_PNR_QA_REGISTRY_DIRECT_BASE_URL=https://registry-direct.example.test',
                        'SKY_TEST_PNR_QA_REGISTRY_DIRECT_ALLOWED_HOSTS=registry-direct.example.test',
                        'SKY_TEST_PNR_QA_TURNSTILE_TOKEN=stale-file-token',
                        'SKY_TEST_PNR_DEFAULT_HOMEMARKET=CL',
                        'SKY_TEST_PNR_DEFAULT_CHANNEL=retail',
                        'SKY_TEST_PNR_DEFAULT_POINT_OF_SALE=CL',
                    ]
                ),
                encoding='utf-8',
            )
            args = create_pnr.build_arg_parser().parse_args(
                [
                    '--config',
                    str(config_path),
                    '--env',
                    'QA',
                    '--origin',
                    'SCL',
                    '--destination',
                    'ANF',
                    '--departure-date',
                    '2030-02-01',
                ]
            )
            with mock.patch.object(
                create_pnr, 'source_defaults_path', return_value=None
            ), mock.patch.dict(os.environ, {}, clear=True):
                config = create_pnr.load_config(args)

            self.assertEqual(config.turnstile_token, 'stale-file-token')

            with mock.patch.object(
                create_pnr, 'source_defaults_path', return_value=None
            ), mock.patch.dict(
                os.environ,
                {'SKY_TEST_PNR_QA_TURNSTILE_TOKEN': 'fresh-runtime-token'},
                clear=True,
            ):
                config = create_pnr.load_config(args)

        self.assertEqual(config.turnstile_token, 'fresh-runtime-token')

    def test_gitlab_resolution_fills_only_missing_subscriptions_in_memory(self):
        api_keys = {name: None for name in create_pnr.API_KEY_ENV_NAMES}
        api_keys['farequoting'] = 'already-present'

        def runner(command, **kwargs):
            self.assertEqual(command[:2], ['glab', 'api'])
            project_id = command[2].split('/')[1]
            variables = {
                '48582467': 'VUE_APP_REGISTRY_SUSCRIPTION_KEY=create-key',
                '54655193': 'VUE_APP_API_MANAGEMENT_SUBSCRIPTION_KEY=seats-key',
                '48172866': 'VUE_APP_API_SKYAIRLINE_SUBSCRIPTION_KEY=passengers-key',
                '51525388': 'VUE_APP_API_SKYAIRLINE_SUBSCRIPTION_KEY=payment-key',
            }
            return mock.Mock(returncode=0, stdout=variables[project_id], stderr='')

        with mock.patch.object(create_pnr.shutil, 'which', return_value='/usr/bin/glab'):
            resolved = create_pnr.resolve_gitlab_api_keys(api_keys, 'QA', runner=runner)

        self.assertEqual(resolved['farequoting'], 'already-present')
        self.assertEqual(resolved['registryCreate'], 'create-key')
        self.assertEqual(resolved['registrySeats'], 'seats-key')
        self.assertEqual(resolved['registryPassengers'], 'passengers-key')
        self.assertEqual(resolved['registryPayment'], 'payment-key')

    def test_gitlab_resolution_failure_preserves_local_diagnostics(self):
        api_keys = {name: None for name in create_pnr.API_KEY_ENV_NAMES}
        leaked = 'subscription=example-sensitive-value'
        runner = mock.Mock(return_value=mock.Mock(returncode=1, stdout='', stderr=leaked))

        with mock.patch.object(create_pnr.shutil, 'which', return_value='/usr/bin/glab'):
            with self.assertRaises(ValueError) as caught:
                create_pnr.resolve_gitlab_api_keys(api_keys, 'QA', runner=runner)

        self.assertIn('example-sensitive-value', str(caught.exception))
        self.assertIn('authenticate glab', str(caught.exception))

    def test_execute_auto_resolves_missing_subscriptions(self):
        with mock.patch.object(
            create_pnr, 'source_defaults_path', return_value=None
        ), mock.patch.object(
            create_pnr, 'discover_workspace_config', return_value=None
        ), mock.patch.dict(
            os.environ,
            {
                'SKY_TEST_PNR_QA_BASE_URL': 'https://qa-api.example.test',
                'SKY_TEST_PNR_QA_ALLOWED_HOSTS': 'qa-api.example.test',
                'SKY_TEST_PNR_QA_REGISTRY_DIRECT_BASE_URL': 'https://registry-direct.example.test',
                'SKY_TEST_PNR_QA_REGISTRY_DIRECT_ALLOWED_HOSTS': 'registry-direct.example.test',
                'SKY_TEST_PNR_DEFAULT_HOMEMARKET': 'CL',
                'SKY_TEST_PNR_DEFAULT_CHANNEL': 'retail',
                'SKY_TEST_PNR_DEFAULT_POINT_OF_SALE': 'CL',
            },
            clear=True,
        ), mock.patch.object(
            create_pnr,
            'resolve_gitlab_api_keys',
            return_value={name: 'resolved' for name in create_pnr.API_KEY_ENV_NAMES},
        ) as resolver:
            args = create_pnr.build_arg_parser().parse_args(
                [
                    '--env',
                    'QA',
                    '--origin',
                    'SCL',
                    '--destination',
                    'ANF',
                    '--departure-date',
                    '2030-02-01',
                    '--execute',
                ]
            )
            config = create_pnr.load_config(args)

        resolver.assert_called_once()
        self.assertEqual(config.missing_secrets(), [])

    def test_flat_install_does_not_invent_missing_non_secret_defaults(self):
        with mock.patch.object(
            create_pnr, 'source_defaults_path', return_value=None
        ), mock.patch.object(
            create_pnr, 'discover_workspace_config', return_value=None
        ), mock.patch.dict(
            os.environ,
            {
                'SKY_TEST_PNR_QA_BASE_URL': 'https://qa-api.example.test',
                'SKY_TEST_PNR_QA_ALLOWED_HOSTS': 'qa-api.example.test',
                'SKY_TEST_PNR_QA_REGISTRY_DIRECT_BASE_URL': 'https://registry-direct.example.test',
                'SKY_TEST_PNR_QA_REGISTRY_DIRECT_ALLOWED_HOSTS': 'registry-direct.example.test',
            },
            clear=True,
        ):
            args = create_pnr.build_arg_parser().parse_args(
                [
                    '--env',
                    'QA',
                    '--origin',
                    'SCL',
                    '--destination',
                    'ANF',
                    '--departure-date',
                    '2030-02-01',
                ]
            )
            with self.assertRaisesRegex(
                ValueError, 'SKY_TEST_PNR_DEFAULT_HOMEMARKET'
            ):
                create_pnr.load_config(args)


class InputSafetyTests(unittest.TestCase):
    def test_cli_does_not_accept_passenger_identity_overrides(self):
        parser = create_pnr.build_arg_parser()

        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            parser.parse_args(
                [
                    '--env',
                    'QA',
                    '--departure-date',
                    '2030-02-01',
                    '--first-name',
                    'REALNAME',
                ]
            )

    def test_dates_must_be_future_and_ordered(self):
        today, search, passenger = valid_inputs(departure_days=-1)
        with self.assertRaisesRegex(ValueError, 'in the future'):
            create_pnr.validate_inputs(search, passenger, today=today)

    def test_paid_pnr_requires_departure_strictly_after_fifteen_days(self):
        for days in (1, 15):
            today, search, passenger = valid_inputs(departure_days=days)
            create_pnr.validate_inputs(search, passenger, today=today)
            with self.assertRaisesRegex(ValueError, 'more than 15 days'):
                create_pnr.validate_inputs(search, passenger, today=today,
                                           payment_intent=True)

        today, search, passenger = valid_inputs(departure_days=16)
        create_pnr.validate_inputs(search, passenger, today=today, payment_intent=True)

        today, search, passenger = valid_inputs(departure_days=30, return_days=20)
        with self.assertRaisesRegex(ValueError, 'on or after'):
            create_pnr.validate_inputs(search, passenger, today=today)

    def test_passenger_counts_require_an_adult_and_one_infant_per_adult(self):
        today, search, passenger = valid_inputs()
        for counts, message in (
            ({'ADT': 0, 'CHD': 1, 'INF': 0}, 'at least one ADT'),
            ({'ADT': 1, 'CHD': 0, 'INF': 2}, 'cannot exceed ADT'),
        ):
            unsupported = create_pnr.SearchParams(
                **{**search.__dict__, 'passengers': counts}
            )
            with self.subTest(counts=counts), self.assertRaisesRegex(ValueError, message):
                create_pnr.validate_inputs(unsupported, passenger, today=today)

    def test_multi_passenger_payload_preserves_count_order_and_types(self):
        _, _, passenger = valid_inputs()

        payload = create_pnr.build_passengers_payload(
            passenger,
            {'ADT': 2, 'CHD': 1, 'INF': 1},
        )

        self.assertEqual(
            [item['passengerInfo']['type'] for item in payload['passengers']],
            ['ADT', 'ADT', 'CHD', 'INF'],
        )
        self.assertEqual(
            [item['passengerIndex'] for item in payload['passengers']],
            [1, 2, 3, 4],
        )
        self.assertEqual(
            [item['orderManager'] for item in payload['passengers']],
            [True, False, False, False],
        )
        self.assertEqual(
            len({item['documentInfo']['documentNumber'] for item in payload['passengers']}),
            4,
        )

    def test_contact_email_must_be_synthetic(self):
        today, search, passenger = valid_inputs()
        real_email = create_pnr.PassengerData(
            **{**passenger.__dict__, 'email': 'customer@company.test'}
        )

        with self.assertRaisesRegex(ValueError, r'qa\.pnr@example\.com'):
            create_pnr.validate_inputs(search, real_email, today=today)

    def test_synthetic_names_are_sabre_compatible_and_have_no_digits(self):
        _, _, passenger = valid_inputs()

        payload = create_pnr.build_passengers_payload(
            passenger,
            {'ADT': 2, 'CHD': 1, 'INF': 0},
        )

        names = [item['passengerDetails']['firstName'] for item in payload['passengers']]
        self.assertEqual(names, ['QATEST', 'QATESTB', 'QATESTC'])
        self.assertTrue(all(name.isalpha() for name in names))

    def test_cli_rejects_unbounded_or_aggressive_polling(self):
        future = (date.today() + timedelta(days=30)).isoformat()
        cases = (
            ('--max-attempts', '31', 'max_attempts'),
            ('--poll-interval', '0', 'poll_interval'),
            (
                '--poll-interval',
                '5',
                'polling window',
            ),
        )
        for flag, value, expected in cases:
            with self.subTest(flag=flag, value=value):
                stderr = io.StringIO()
                arguments = [
                    '--env',
                    'QA',
                    '--origin',
                    'SCL',
                    '--destination',
                    'ANF',
                    '--departure-date',
                    future,
                    '--max-attempts',
                    '30',
                    flag,
                    value,
                ]
                with contextlib.redirect_stderr(stderr):
                    status = create_pnr.main(arguments)
                self.assertEqual(status, 2)
                self.assertIn(expected, stderr.getvalue())


class DeterministicFlowTests(unittest.TestCase):
    def test_credentialed_client_rejects_redirects(self):
        handler = create_pnr.RejectRedirectHandler()

        with self.assertRaisesRegex(RuntimeError, 'redirects are forbidden'):
            handler.redirect_request(
                urllib.request.Request(
                    'https://qa-api.example.test/source',
                    headers={'ocp-apim-subscription-key': 'placeholder'},
                ),
                None,
                302,
                'Found',
                {},
                'https://other.example.test/target',
            )

    def test_credentialed_client_rejects_absolute_cross_origin_path(self):
        opener = mock.Mock(side_effect=AssertionError('network must not open'))
        client = create_pnr.SkyApiClient(environment_config(), opener=opener)

        with self.assertRaisesRegex(ValueError, 'escaped'):
            client.request('GET', 'https://other.example.test/path')

        opener.assert_not_called()

    def test_credentialed_client_identifies_qdd_to_cloudflare(self):
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = b'{}'
        opener = mock.Mock(return_value=response)
        client = create_pnr.SkyApiClient(environment_config(), opener=opener)

        client.request('GET', '/health')

        request = opener.call_args.args[0]
        self.assertEqual(request.get_header('Accept'), 'application/json')
        self.assertEqual(
            request.get_header('User-agent'),
            'QDD-Sky/sky-create-test-pnr',
        )

    def test_cheapest_numeric_fare_is_selected(self):
        flight, fare = create_pnr._find_cheapest_fare(
            [
                {'fares': [{'brandId': 'HIGH', 'total': {'amount': 90}}]},
                {'fares': [{'brandId': 'LOW', 'total': {'amount': 20}}]},
            ],
            0,
        )

        self.assertEqual(fare['brandId'], 'LOW')
        self.assertEqual(flight['fares'][0]['brandId'], 'LOW')

    def test_flow_uses_expected_calls_and_never_mutates_payment(self):
        _, search, passenger = valid_inputs()
        client = FakeClient()

        result = create_pnr.run_flow(
            environment_config(),
            search,
            passenger,
            max_attempts=1,
            poll_interval=0,
            client=client,
            sleeper=lambda _: None,
        )

        self.assertEqual(result['pnr'], 'ABC123')
        self.assertFalse(result['paymentPerformed'])
        self.assertEqual(
            [call['method'] for call in client.calls],
            ['POST', 'POST', 'PUT', 'PATCH', 'GET'],
        )
        registry_call = client.calls[1]
        self.assertEqual(registry_call['path'], '/registry-manager/v1/registry/create')
        self.assertEqual(registry_call['headers']['hash'], 'farequoting-hash')
        payment_calls = [call for call in client.calls if call['path'].endswith('/payment')]
        self.assertEqual([call['method'] for call in payment_calls], ['GET'])
        passenger_call = next(
            call for call in client.calls if call['path'].endswith('/update-passengers')
        )
        self.assertEqual(
            passenger_call['path'],
            '/v2/registry/registry-test-id/update-passengers',
        )
        self.assertNotIn('x-turnstile-token', passenger_call['headers'])
        self.assertIsNone(passenger_call['credential_slot'])
        self.assertEqual(
            passenger_call['base_url'],
            'https://registry-direct.example.test',
        )

    def test_missing_turnstile_token_blocks_before_any_network_call(self):
        _, search, passenger = valid_inputs()
        client = FakeClient()
        config = create_pnr.EnvironmentConfig(
            **{**environment_config().__dict__, 'turnstile_token': None}
        )

        with self.assertRaisesRegex(ValueError, 'fresh Turnstile token'):
            create_pnr.run_flow(
                config,
                search,
                passenger,
                max_attempts=1,
                poll_interval=0,
                passenger_mode='turnstile-v1',
                client=client,
            )

        self.assertEqual(client.calls, [])

    def test_resume_registry_skips_creation_and_seats(self):
        _, search, passenger = valid_inputs()
        client = ResumeClient()
        registry_id = '6a99bf8a2ac7e8c6caef8b61'

        result = create_pnr.run_flow(
            environment_config(),
            search,
            passenger,
            max_attempts=1,
            poll_interval=0,
            resume_registry_id=registry_id,
            client=client,
            sleeper=lambda _: None,
        )

        self.assertEqual(result['registryId'], registry_id)
        self.assertEqual([call['method'] for call in client.calls], ['GET', 'PATCH', 'GET'])
        self.assertEqual(
            client.calls[1]['path'],
            f'/v2/registry/{registry_id}/update-passengers',
        )

    def test_turnstile_v1_is_an_explicit_fallback(self):
        _, search, passenger = valid_inputs()
        client = ResumeClient()

        create_pnr.run_flow(
            environment_config(),
            search,
            passenger,
            max_attempts=1,
            poll_interval=0,
            passenger_mode='turnstile-v1',
            resume_registry_id='6a99bf8a2ac7e8c6caef8b61',
            client=client,
            sleeper=lambda _: None,
        )

        self.assertEqual(
            client.calls[1]['path'],
            '/registry-manager/v1/registry/6a99bf8a2ac7e8c6caef8b61/update-passengers',
        )
        self.assertEqual(
            client.calls[1]['headers']['x-turnstile-token'],
            'fresh-turnstile-token',
        )

    def test_resume_terminal_failure_does_not_repeat_passenger_mutation(self):
        _, search, passenger = valid_inputs()
        client = FakeClient()
        client.request = mock.Mock(
            return_value={'registryStatus': {'lastStatusValue': 'FAILED'}}
        )

        result = create_pnr.run_flow(
            environment_config(),
            search,
            passenger,
            max_attempts=1,
            poll_interval=0,
            resume_registry_id='6a99bf8a2ac7e8c6caef8b61',
            client=client,
        )

        self.assertEqual(result['terminalStatus'], 'NO_PNR_FAILED')
        self.assertEqual(client.request.call_count, 1)
        self.assertTrue(client.request.call_args.args[1].endswith('/payment'))

    def test_resume_pending_registry_only_polls_and_does_not_repeat_passenger_mutation(self):
        _, search, passenger = valid_inputs()
        client = PendingResumeClient()

        result = create_pnr.run_flow(
            environment_config(),
            search,
            passenger,
            max_attempts=1,
            poll_interval=0,
            resume_registry_id='6a99bf8a2ac7e8c6caef8b61',
            client=client,
            sleeper=lambda _: None,
        )

        self.assertEqual(result['pnr'], 'ABC123')
        self.assertEqual([call['method'] for call in client.calls], ['GET', 'GET'])

    def test_local_token_file_does_not_require_owner_only_permissions(self):
        with tempfile.TemporaryDirectory() as temporary:
            token_path = Path(temporary) / 'turnstile-token'
            token_path.write_text('fresh-token\n', encoding='utf-8')
            token_path.chmod(0o644)
            self.assertEqual(create_pnr.read_local_secret(str(token_path)), 'fresh-token')

    def test_failure_after_registry_creation_preserves_partial_state(self):
        _, search, passenger = valid_inputs()

        with self.assertRaises(create_pnr.FlowExecutionError) as caught:
            create_pnr.run_flow(
                environment_config(),
                search,
                passenger,
                max_attempts=1,
                poll_interval=0,
                client=FailingPassengerClient(),
                sleeper=lambda _: None,
            )

        partial = caught.exception.payload()['partialState']
        self.assertEqual(partial['registryId'], 'registry-test-id')
        self.assertEqual(partial['lastStatus'], 'NOT_POLLED')
        self.assertFalse(partial['paymentPerformed'])
        self.assertEqual(partial['completedCalls'][0], 'POST /farequoting/v1/search/flight?stage=IS')

    def test_dry_run_preserves_synthetic_passenger_and_does_not_open_network(self):
        future = (date.today() + timedelta(days=30)).isoformat()
        env = {
            'SKY_TEST_PNR_QA_BASE_URL': 'https://qa-api.example.test',
            'SKY_TEST_PNR_QA_ALLOWED_HOSTS': 'qa-api.example.test',
            'SKY_TEST_PNR_QA_REGISTRY_DIRECT_BASE_URL': 'https://registry-direct.example.test',
            'SKY_TEST_PNR_QA_REGISTRY_DIRECT_ALLOWED_HOSTS': 'registry-direct.example.test',
            'SKY_TEST_PNR_QA_FAREQUOTING_API_KEY': 'fare-secret',
        }
        stdout = io.StringIO()
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(
            create_pnr.urllib.request,
            'urlopen',
            side_effect=AssertionError('network should not be called'),
        ), contextlib.redirect_stdout(stdout):
            status = create_pnr.main(
                [
                    '--env',
                    'QA',
                    '--origin',
                    'SCL',
                    '--destination',
                    'ANF',
                    '--departure-date',
                    future,
                    '--flight-type',
                    'OW',
                ]
            )

        output = stdout.getvalue()
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(output)['config']['apiKeys']['farequoting'], '<set>')
        passenger = json.loads(output)['passenger']
        self.assertEqual(passenger['passengers'][0]['passengerDetails']['firstName'], 'QATEST')
        self.assertEqual(passenger['passengers'][0]['passengerDetails']['lastName'], 'SYNTHETIC')
        self.assertEqual(passenger['passengers'][0]['passengerInfo']['emails'], ['qa.pnr@example.com'])
        self.assertEqual(passenger['passengers'][0]['passengerInfo']['phones'][0]['number'], '900000000')

    def test_http_error_preserves_qa_response_body(self):
        leaked = b'customer@example.com token=' + b'example-sensitive-value'

        def failing_opener(*_args, **_kwargs):
            raise urllib.error.HTTPError(
                'https://qa-api.example.test/path',
                400,
                'Bad Request',
                {},
                io.BytesIO(leaked),
            )

        client = create_pnr.SkyApiClient(environment_config(), opener=failing_opener)
        with self.assertRaises(RuntimeError) as caught:
            client.request('GET', '/path')

        self.assertIn('customer@example.com', str(caught.exception))
        self.assertIn('example-sensitive-value', str(caught.exception))
        self.assertIn('response body:', str(caught.exception))


if __name__ == '__main__':
    unittest.main()
