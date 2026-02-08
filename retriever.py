def retrieve_rules(template: str) -> str:
    # Fallback rules if file missing (critical for prototype reliability)
    fallback_rules = """Article 26(1)(a) CRR: Common Equity Tier 1 (CET1) comprises paid-up capital and retained earnings that meet loss absorbency criteria.
Article 28 CRR: Additional Tier 1 instruments must be perpetual, with fully discretionary coupons and loss absorption via write-down/conversion.
Article 63 CRR: Tier 2 capital includes subordinated debt with original maturity ≥5 years and no incentives to redeem.
Annex II COREP instructions: 
  - Row 010 = CET1 capital 
  - Row 020 = Additional Tier 1 capital 
  - Row 030 = Tier 2 capital 
  - Row 040 = Total capital (sum of rows 010-030)"""
    
    if template != "C_01.00":
        return ""
    
    try:
        with open("data/rules.txt", "r", encoding="utf-8") as f:
            content = f.read().strip()
            return content if content else fallback_rules
    except FileNotFoundError:
        # Create minimal rules file automatically
        import os
        os.makedirs("data", exist_ok=True)
        with open("data/rules.txt", "w", encoding="utf-8") as f:
            f.write(fallback_rules)
        return fallback_rules
    except Exception:
        return fallback_rules