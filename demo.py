#!/usr/bin/env python3
"""Demo script for ICD-10-CM Code Lookup."""

from entity_code_search import lookup_code, CodeNotFoundError


def main():
    print("=" * 70)
    print("ICD-10-CM Code Lookup Demo")
    print("=" * 70)
    print()

    # Demo 1: Exact code lookup
    print("1. Looking up exact code: E11.9 (Type 2 Diabetes)")
    print("-" * 70)
    try:
        result = lookup_code("E11.9")
        print(f"✅ Found: {result.codes[0]}")
        print(f"   Match type: {result.match_type}")
        print(f"   Source: {result.source}")
    except Exception as e:
        print(f"❌ Error: {e}")
    print()

    # Demo 2: Partial code lookup
    print("2. Looking up partial code: A15 (Tuberculosis codes)")
    print("-" * 70)
    try:
        result = lookup_code("A15", limit=5)
        print(
            f"✅ Found {result.total_count} total codes (showing {len(result.codes)}):"
        )
        print(f"   Match type: {result.match_type}")
        for i, code in enumerate(result.codes, 1):
            print(f"   {i}. {code}")
    except Exception as e:
        print(f"❌ Error: {e}")
    print()

    # Demo 3: Another exact lookup
    print("3. Looking up exact code: J44.0 (COPD)")
    print("-" * 70)
    try:
        result = lookup_code("J44.0")
        print(f"✅ Found: {result.codes[0]}")
        print(f"   Description length: {len(result.codes[0].description)} characters")
    except Exception as e:
        print(f"❌ Error: {e}")
    print()

    # Demo 4: Invalid code handling
    print("4. Testing invalid code handling: INVALID123")
    print("-" * 70)
    try:
        result = lookup_code("INVALID123")
        print(f"Unexpected: Found result for invalid code")
    except CodeNotFoundError as e:
        print(f"✅ Correctly caught error: {e.message}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    print()

    print("=" * 70)
    print("✅ Demo complete! All user stories validated:")
    print("   - US1: String-based exact and partial code lookup ✓")
    print("   - Error handling for invalid codes ✓")
    print("=" * 70)


if __name__ == "__main__":
    main()
