from copy import deepcopy
from decimal import Decimal
import unittest
from unittest.mock import patch

import matching_engine as engine


class MatchingTests(unittest.TestCase):
    donation = {"id":"d1", "name":"Demo", "city":"Coimbatore", "pincode":"641001",
                "item":"Blankets", "quantity":Decimal(20), "status":"Pending"}

    def request(self, id, **overrides):
        return {"id":id, "organization":"Demo NGO", "organizationType":"NGO",
                "city":"Coimbatore", "pincode":"641001", "item":"Blankets",
                "requiredQuantity":Decimal(40), "availableStock":Decimal(10),
                "beneficiaries":50, "urgency":"Critical", "status":"Pending",
                **overrides}

    def weather(self, city):
        self.assertEqual(city, "Coimbatore")
        return {"source":"Open-Meteo", "status":"available", "temperature":8, "observedAt":"2026-12-20T00:00"}

    def test_stock_and_priority(self):
        rows = [self.request("low", urgency="Low"), self.request("critical")]
        baseline = deepcopy(rows)
        result = engine.recommend(self.donation, rows, self.weather)
        self.assertEqual(result["matches"][0]["requestId"], "critical")
        self.assertEqual(result["matches"][0]["priorityScore"], 100)
        self.assertEqual(result["matches"][0]["recommendedQuantity"], 20)
        self.assertEqual(result["eligibleShortage"], 60)
        self.assertEqual(result["matches"][0]["shortage"], 30)
        self.assertEqual(rows, baseline)  # read-only recommendations

    def test_multi_request_capacity_shortage(self):
        result = engine.recommend(self.donation, [
            self.request("a", requiredQuantity=12, availableStock=2),
            self.request("b", requiredQuantity=10, availableStock=5),
            self.request("c", requiredQuantity=14, availableStock=0)], self.weather)
        self.assertEqual(sum(m["recommendedQuantity"] for m in result["matches"]), 20)
        self.assertTrue(all(0 < m["recommendedQuantity"] <= m["shortage"] for m in result["matches"]))

    def test_city_item_status_filter(self):
        rows = [self.request("different_city", city="Delhi"), self.request("different_item", item="Gloves"),
                self.request("fulfilled", status="Fulfilled"), self.request("sufficient", availableStock=40),
                self.request("valid", city="  coimbatore  ")]
        result = engine.recommend(self.donation, rows, self.weather)
        self.assertEqual([m["requestId"] for m in result["matches"]], ["valid"])

    def test_unavailable_weather(self):
        result = engine.recommend(self.donation,[self.request("r")],
                                 lambda city: {"status":"unavailable","temperature":None,"source":"Open-Meteo","observedAt":None})
        self.assertEqual(result["matches"][0]["priorityScore"],70)
        self.assertIsNone(result["matches"][0]["temperature"])

    def test_no_candidates_skips_external_network(self):
        with patch.object(engine,"fetch_json",side_effect=AssertionError):
            self.assertEqual(engine.recommend(self.donation, [])["weather"]["status"], "not_needed")

    def test_weather_lookup_and_cache(self):
        engine.WEATHER_CACHE.clear()
        with patch.object(engine, "fetch_json", side_effect=[
            {"results":[{"name":"Coimbatore","country_code":"IN","latitude":11,"longitude":77}]},
            {"current":{"temperature_2m":18,"time":"2026-12-20T00:00"}}]) as fetch:
            self.assertEqual(engine.get_city_weather("Coimbatore")["temperature"],18)
            self.assertEqual(engine.get_city_weather("Coimbatore")["status"],"available")
            self.assertEqual(fetch.call_count,2)
            self.assertEqual(fetch.call_args_list[0].args[1]["countryCode"],"IN")
        engine.WEATHER_CACHE.clear()

    def test_external_provider_failure(self):
        engine.WEATHER_CACHE.clear()
        with patch.object(engine,"fetch_json",side_effect=OSError):
            self.assertEqual(engine.get_city_weather("Coimbatore")["status"],"unavailable")
        engine.WEATHER_CACHE.clear()
