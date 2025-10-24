#!/usr/bin/env python3
"""
ChillMCP 서버 검증 테스트 스크립트
응답 형식이 요구사항대로 파싱 가능한지 검증
"""

import re


def validate_response(response_text):
    """응답 형식 검증"""
    # Break Summary 추출
    break_summary_pattern = r"Break Summary:\s*(.+?)(?:\n|$)"
    break_summary = re.search(break_summary_pattern, response_text, re.MULTILINE)

    # Stress Level 추출 (0-100 범위)
    stress_level_pattern = r"Stress Level:\s*(\d{1,3})"
    stress_level = re.search(stress_level_pattern, response_text)

    # Boss Alert Level 추출 (0-5 범위)
    boss_alert_pattern = r"Boss Alert Level:\s*([0-5])"
    boss_alert = re.search(boss_alert_pattern, response_text)

    # 검증
    if not stress_level or not boss_alert:
        return False, "필수 필드 누락"

    stress_val = int(stress_level.group(1))
    boss_val = int(boss_alert.group(1))

    if not (0 <= stress_val <= 100):
        return False, f"Stress Level 범위 오류: {stress_val}"

    if not (0 <= boss_val <= 5):
        return False, f"Boss Alert Level 범위 오류: {boss_val}"

    return True, {
        "break_summary": break_summary.group(1) if break_summary else None,
        "stress_level": stress_val,
        "boss_alert_level": boss_val
    }


def test_response_format():
    """테스트 케이스"""
    # 테스트 응답 예시
    test_response = """😌 잠시 눈을 감고 심호흡... 아~ 살 것 같다!

Break Summary: Basic break for mental refresh
Stress Level: 45
Boss Alert Level: 1"""

    print("=" * 50)
    print("응답 형식 검증 테스트")
    print("=" * 50)
    print("\n테스트 응답:")
    print(test_response)
    print("\n" + "=" * 50)

    valid, result = validate_response(test_response)

    if valid:
        print("✅ 검증 성공!")
        print(f"   Break Summary: {result['break_summary']}")
        print(f"   Stress Level: {result['stress_level']}")
        print(f"   Boss Alert Level: {result['boss_alert_level']}")
    else:
        print(f"❌ 검증 실패: {result}")

    return valid


if __name__ == "__main__":
    success = test_response_format()
    exit(0 if success else 1)
