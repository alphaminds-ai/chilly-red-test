"""Tests for scripts/github_quota.py — pure logic, no network, no GitHub API.

Run from payload root:
    python3 -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import github_quota as gq  # noqa: E402


class TestBudgets(unittest.TestCase):
    def test_default_budgets_are_4000_400_60_20_cache10m_stop500(self):
        b = gq.DEFAULT_BUDGETS
        self.assertEqual(b.hourly_total, 4000)
        self.assertEqual(b.hourly_per_agent, 400)
        self.assertEqual(b.per_minute_total, 60)
        self.assertEqual(b.per_cycle_per_agent, 20)
        self.assertEqual(b.cache_ttl_s, 600)  # 10 minutes
        self.assertEqual(b.stop_below_remaining, 500)

    def test_alert_levels(self):
        self.assertEqual(gq.alert_level(4000), "ok")
        self.assertEqual(gq.alert_level(1500), "ok")
        self.assertEqual(gq.alert_level(1499), "warn")
        self.assertEqual(gq.alert_level(1000), "warn")
        self.assertEqual(gq.alert_level(999), "critical")
        self.assertEqual(gq.alert_level(500), "critical")
        self.assertEqual(gq.alert_level(499), "stop")
        self.assertEqual(gq.alert_level(0), "stop")

    def test_should_stop_below_500_only(self):
        self.assertFalse(gq.should_stop(500))
        self.assertTrue(gq.should_stop(499))


class TestHeaderParsing(unittest.TestCase):
    def test_parse_rate_limit_headers_case_insensitive(self):
        rl = gq.parse_rate_limit_headers({
            "X-RateLimit-Limit": "5000",
            "x-ratelimit-remaining": "4321",
            "X-RATELIMIT-RESET": "1766116800",
            "x-ratelimit-used": "679",
            "x-ratelimit-resource": "core",
        })
        self.assertEqual((rl.limit, rl.remaining, rl.used, rl.resource),
                         (5000, 4321, 679, "core"))
        self.assertEqual(rl.reset_epoch, 1766116800)

    def test_parse_missing_headers_returns_none_fields_not_crash(self):
        rl = gq.parse_rate_limit_headers({})
        self.assertIsNone(rl.remaining)
        self.assertIsNone(rl.reset_epoch)

    def test_parse_garbage_values_ignored(self):
        rl = gq.parse_rate_limit_headers({"x-ratelimit-remaining": "soon"})
        self.assertIsNone(rl.remaining)


class TestDecision(unittest.TestCase):
    def test_stop_below_500_blocks_polling_and_normal(self):
        for prio in ("background", "normal"):
            d = gq.evaluate_request(remaining=499, priority=prio)
            self.assertFalse(d.allowed, prio)
            self.assertEqual(d.action, "stop")

    def test_stop_below_500_still_allows_essential_with_alert(self):
        d = gq.evaluate_request(remaining=100, priority="essential")
        self.assertTrue(d.allowed)
        self.assertEqual(d.alert, "stop")

    def test_critical_blocks_background_allows_normal(self):
        self.assertFalse(gq.evaluate_request(999, "background").allowed)
        self.assertTrue(gq.evaluate_request(999, "normal").allowed)

    def test_unknown_remaining_defers_background(self):
        # Unknown != plenty. Never poll blind.
        d = gq.evaluate_request(remaining=None, priority="background")
        self.assertFalse(d.allowed)
        self.assertEqual(d.action, "defer")

    def test_healthy_allows_all(self):
        for prio in ("background", "normal", "essential"):
            self.assertTrue(gq.evaluate_request(4000, prio).allowed)

    def test_invalid_priority_rejected(self):
        with self.assertRaises(ValueError):
            gq.evaluate_request(4000, "urgent-ish")


class TestSlidingWindowBudgets(unittest.TestCase):
    NOW = 10_000.0

    def events(self, n, agent="a", age=10):
        return [(self.NOW - age, agent)] * n

    def test_hourly_total_4000(self):
        # Spread across the hour (and across agents) so only the hourly
        # total can fire, not the per-minute or per-agent caps.
        spread = lambda n: [(self.NOW - 60 - i * 0.8, f"agent{i % 50}")
                            for i in range(n)]
        ok = gq.check_budgets(spread(3999), agent="b", now=self.NOW)
        self.assertTrue(ok.allowed)
        over = gq.check_budgets(spread(4000), agent="b", now=self.NOW)
        self.assertFalse(over.allowed)
        self.assertIn("hourly_total", over.reason)

    def test_hourly_per_agent_400(self):
        # Spread over the hour so the per-minute cap does not fire first.
        ev = [(self.NOW - 60 - i * 5, "a") for i in range(400)]
        d = gq.check_budgets(ev, agent="a", now=self.NOW)
        self.assertFalse(d.allowed)
        self.assertIn("hourly_per_agent", d.reason)
        # A different agent is not blocked by a's usage (total still < 4000).
        self.assertTrue(gq.check_budgets(ev, agent="b", now=self.NOW).allowed)

    def test_per_minute_total_60(self):
        ev = [(self.NOW - 5, f"agent{i % 9}") for i in range(60)]
        d = gq.check_budgets(ev, agent="new", now=self.NOW)
        self.assertFalse(d.allowed)
        self.assertIn("per_minute_total", d.reason)

    def test_per_cycle_per_agent_20(self):
        d = gq.check_budgets([], agent="a", now=self.NOW, cycle_used=20)
        self.assertFalse(d.allowed)
        self.assertIn("per_cycle_per_agent", d.reason)
        self.assertTrue(
            gq.check_budgets([], agent="a", now=self.NOW, cycle_used=19).allowed)

    def test_old_events_expire_from_window(self):
        ev = [(self.NOW - 3601, "a")] * 5000
        self.assertTrue(gq.check_budgets(ev, agent="a", now=self.NOW).allowed)


class TestCacheAndConditional(unittest.TestCase):
    def test_fresh_within_10_minutes_stale_after(self):
        e = gq.CacheEntry(key="k", etag='"abc"', stored_at=1000.0)
        self.assertTrue(e.is_fresh(now=1000.0 + 599))
        self.assertFalse(e.is_fresh(now=1000.0 + 600))
        self.assertFalse(e.is_fresh(now=1000.0 + 601))

    def test_conditional_headers_from_etag_and_last_modified(self):
        e = gq.CacheEntry(key="k", etag='"abc"',
                          last_modified="Sat, 19 Dec 2026 04:00:00 GMT",
                          stored_at=0.0)
        h = gq.conditional_headers(e)
        self.assertEqual(h["If-None-Match"], '"abc"')
        self.assertEqual(h["If-Modified-Since"],
                         "Sat, 19 Dec 2026 04:00:00 GMT")

    def test_no_validators_no_conditional_headers(self):
        e = gq.CacheEntry(key="k", stored_at=0.0)
        self.assertEqual(gq.conditional_headers(e), {})

    def test_304_refreshes_freshness_without_new_payload(self):
        e = gq.CacheEntry(key="k", etag='"abc"', stored_at=0.0, payload={"x": 1})
        r = gq.refresh_on_304(e, now=5000.0)
        self.assertEqual(r.payload, {"x": 1})
        self.assertTrue(r.is_fresh(now=5000.0 + 599))


class TestDedupAndBatch(unittest.TestCase):
    def test_dedup_key_ignores_query_order_and_auth(self):
        k1 = gq.dedup_key("get", "https://api.github.com/repos/o/r/issues",
                          {"state": "open", "per_page": 100})
        k2 = gq.dedup_key("GET", "https://api.github.com/repos/o/r/issues",
                          {"per_page": 100, "state": "open"})
        self.assertEqual(k1, k2)
        self.assertNotIn("token", k1.lower())

    def test_dedup_key_distinguishes_path_and_params(self):
        a = gq.dedup_key("GET", "/repos/o/r/issues", {"state": "open"})
        b = gq.dedup_key("GET", "/repos/o/r/issues", {"state": "closed"})
        c = gq.dedup_key("GET", "/repos/o/r/pulls", {"state": "open"})
        self.assertNotEqual(a, b)
        self.assertNotEqual(a, c)

    def test_dedupe_requests_preserves_first_occurrence_order(self):
        reqs = [("GET", "/a", {}), ("GET", "/b", {}), ("GET", "/a", {})]
        out = gq.dedupe_requests(reqs)
        self.assertEqual(out, [("GET", "/a", {}), ("GET", "/b", {})])

    def test_plan_batches_dedupes_and_chunks(self):
        batches = gq.plan_batches([1, 2, 2, 3, 4, 5], batch_size=2)
        self.assertEqual(batches, [[1, 2], [3, 4], [5]])

    def test_plan_batches_rejects_bad_size(self):
        with self.assertRaises(ValueError):
            gq.plan_batches([1], batch_size=0)

    def test_per_page_capped_at_100(self):
        self.assertEqual(gq.capped_per_page(500), 100)
        self.assertEqual(gq.capped_per_page(30), 30)
        self.assertEqual(gq.capped_per_page(0), 1)


class TestBackoff(unittest.TestCase):
    def test_exponential_growth_and_cap(self):
        self.assertEqual(gq.backoff_delay(0), 2.0)
        self.assertEqual(gq.backoff_delay(1), 4.0)
        self.assertEqual(gq.backoff_delay(3), 16.0)
        self.assertEqual(gq.backoff_delay(20), 300.0)  # capped

    def test_retry_after_wins_when_longer(self):
        self.assertEqual(gq.backoff_delay(0, retry_after_s=120), 120.0)

    def test_reset_epoch_wins_when_longer(self):
        d = gq.backoff_delay(0, now=1000.0, reset_epoch=1600)
        self.assertEqual(d, 600.0)

    def test_jitter_is_bounded_and_deterministic_when_injected(self):
        d = gq.backoff_delay(2, jitter_fraction=0.5)  # 8 * 1.5
        self.assertEqual(d, 12.0)
        with self.assertRaises(ValueError):
            gq.backoff_delay(0, jitter_fraction=2.0)


class TestPollingAndForecast(unittest.TestCase):
    def test_event_driven_means_no_routine_poll_when_healthy(self):
        # Primary path is events/webhooks; fallback poll is slow, not absent
        # only when stopped. Healthy fallback = 15 min, never seconds.
        self.assertEqual(gq.recommended_poll_interval_s(4000), 900)
        self.assertEqual(gq.recommended_poll_interval_s(1499), 1800)
        self.assertEqual(gq.recommended_poll_interval_s(999), 3600)

    def test_no_polling_below_stop_threshold(self):
        self.assertIsNone(gq.recommended_poll_interval_s(499))
        self.assertIsNone(gq.recommended_poll_interval_s(None))

    def test_forecast_minutes_to_stop_threshold(self):
        f = gq.forecast(remaining=1500, burn_per_min=50, now=0.0,
                        reset_epoch=3600)
        self.assertEqual(f.minutes_to_stop, 20.0)  # (1500-500)/50
        self.assertTrue(f.will_hit_stop_before_reset)

    def test_forecast_zero_burn_never_exhausts(self):
        f = gq.forecast(remaining=1500, burn_per_min=0, now=0.0,
                        reset_epoch=3600)
        self.assertIsNone(f.minutes_to_stop)
        self.assertFalse(f.will_hit_stop_before_reset)

    def test_classify_polling_gets_as_background_writes_essential(self):
        self.assertEqual(
            gq.classify_request("GET", "/repos/o/r/actions/runs"), "background")
        self.assertEqual(
            gq.classify_request("GET", "/repos/o/r/issues"), "background")
        self.assertEqual(
            gq.classify_request("PUT", "/repos/o/r/pulls/1/merge"), "essential")
        self.assertEqual(
            gq.classify_request("POST", "/repos/o/r/issues/1/comments"), "normal")


if __name__ == "__main__":
    unittest.main()
