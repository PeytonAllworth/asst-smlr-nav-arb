from model.nav_model import nav_share_clean, nav_share_adjusted, implied_smlr_price

def test_nav_reasonable_levels():
    clean = nav_share_clean()
    adj = nav_share_adjusted()
    assert 1.40 < adj < clean < 2.10  # sanity band around ~$1.5–$1.7

def test_implied_smlr_rough():
    p = implied_smlr_price(1.0, adjusted=False)
    assert 33 <= p <= 37  # ~35 clean
