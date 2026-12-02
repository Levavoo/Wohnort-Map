from app.services.regional_context import eligible_municipalities, settlement_context


def test_population_includes_both_endpoints():
    flensburg = "01001000"
    residents = settlement_context(flensburg)["residents"]
    assert residents == 95_568
    assert flensburg in eligible_municipalities(residents, residents)
    assert flensburg not in eligible_municipalities(None, residents - 1)
    assert flensburg not in eligible_municipalities(residents + 1, None)


def test_hanau_uses_geography_for_each_reporting_period():
    old = settlement_context("06435014")
    assert old == settlement_context("06415000")
    assert old["unemployment"]["district_key"] == "06415"
    assert old["income"]["district_key"] == "06435"
    assert {row["district_key"] for row in old["crime"]} == {"06435"}
