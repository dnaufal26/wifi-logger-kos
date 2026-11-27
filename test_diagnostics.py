from unittest import TestCase

from diagnostics import NO_REPLY, OK, classify_sample
from monitor import interpret_routes

DEFAULT = "0.0.0.0 0.0.0.0 172.16.10.1 172.16.11.89 35"
VPN = "0.0.0.0 128.0.0.0 192.168.0.1 10.0.5.62 6"


class RouteTests(TestCase):
    def test_wifi_route(self):
        self.assertEqual(interpret_routes(DEFAULT), OK)

    def test_vpn_more_specific_than_default(self):
        self.assertEqual(interpret_routes(f"{DEFAULT}\n{VPN}"), "ALTERNATE_ROUTE")


class DiagnosisTests(TestCase):
    def test_vpn_cannot_mark_kos_as_normal(self):
        self.assertEqual(
            classify_sample("ALTERNATE_ROUTE", OK, OK, OK, OK, OK, OK, OK),
            "ALTERNATE_ROUTE",
        )

    def test_http_redirect_with_working_https(self):
        self.assertEqual(
            classify_sample(OK, OK, OK, OK, OK, "HTTP_REDIRECT", OK, "WEB_FAILED"),
            "WEB_OK",
        )

    def test_possible_login(self):
        self.assertEqual(
            classify_sample(OK, OK, OK, OK, OK, "HTTP_REDIRECT", "WEB_FAILED", "WEB_FAILED"),
            "LOGIN_POSSIBLE",
        )

    def test_dns_fails_while_ip_is_reachable(self):
        self.assertEqual(
            classify_sample(OK, OK, OK, OK, OK, "DNS_FAILED", "DNS_FAILED", "DNS_FAILED"),
            "DNS_ISSUE",
        )

    def test_gateway_reply_separates_local_and_upstream_symptoms(self):
        for router, expected in ((NO_REPLY, "LOCAL_ACCESS"), (OK, "UPSTREAM_ACCESS")):
            with self.subTest(router=router):
                self.assertEqual(
                    classify_sample(OK, router, NO_REPLY, NO_REPLY, NO_REPLY,
                                    "WEB_FAILED", "WEB_FAILED", "WEB_FAILED"),
                    expected,
                )
