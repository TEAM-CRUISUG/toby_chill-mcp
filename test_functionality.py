#!/usr/bin/env python3
"""
ChillMCP 기능 검증 테스트
모든 필수 기능이 정상 작동하는지 확인
"""

import subprocess
import json
import time
import re
import sys


def test_command_line_params():
    """테스트 1: 커맨드라인 파라미터 인식 (필수 ⚠️)"""
    print("\n" + "="*60)
    print("테스트 1: 커맨드라인 파라미터 인식")
    print("="*60)

    # --help 테스트
    result = subprocess.run(
        ["python", "main.py", "--help"],
        capture_output=True,
        text=True
    )

    if "--boss_alertness" in result.stdout and "--boss_alertness_cooldown" in result.stdout:
        print("✅ 커맨드라인 파라미터 --boss_alertness 인식")
        print("✅ 커맨드라인 파라미터 --boss_alertness_cooldown 인식")
        return True
    else:
        print("❌ 커맨드라인 파라미터 인식 실패")
        return False


def test_invalid_params():
    """테스트 2: 잘못된 파라미터 검증"""
    print("\n" + "="*60)
    print("테스트 2: 잘못된 파라미터 검증")
    print("="*60)

    tests_passed = True

    # boss_alertness 범위 초과
    result = subprocess.run(
        ["python", "main.py", "--boss_alertness", "150"],
        capture_output=True,
        text=True
    )

    # stdout과 stderr 모두 확인
    output = result.stdout + result.stderr
    if "Error" in output and "boss_alertness" in output and result.returncode != 0:
        print("✅ boss_alertness 범위 검증 통과 (150 거부)")
    else:
        print("❌ boss_alertness 범위 검증 실패")
        tests_passed = False

    # boss_alertness_cooldown 음수
    result = subprocess.run(
        ["python", "main.py", "--boss_alertness_cooldown", "-10"],
        capture_output=True,
        text=True
    )

    output = result.stdout + result.stderr
    if "Error" in output and "cooldown" in output and result.returncode != 0:
        print("✅ boss_alertness_cooldown 범위 검증 통과 (-10 거부)")
    else:
        print("❌ boss_alertness_cooldown 범위 검증 실패")
        tests_passed = False

    return tests_passed


def test_response_format():
    """테스트 3: 응답 형식 정규표현식 파싱"""
    print("\n" + "="*60)
    print("테스트 3: 응답 형식 파싱")
    print("="*60)

    # 테스트 응답 생성
    import main

    # 상태 초기화
    main.init_agent_state(50, 300)

    # 응답 생성
    response = main.format_response("😌", "테스트 메시지", "Test break activity")

    print("\n생성된 응답:")
    print(response)
    print()

    # 정규표현식 파싱
    break_summary_pattern = r"Break Summary:\s*(.+?)(?:\n|$)"
    stress_level_pattern = r"Stress Level:\s*(\d{1,3})"
    boss_alert_pattern = r"Boss Alert Level:\s*([0-5])"

    break_match = re.search(break_summary_pattern, response, re.MULTILINE)
    stress_match = re.search(stress_level_pattern, response)
    boss_match = re.search(boss_alert_pattern, response)

    tests_passed = True

    if break_match:
        print(f"✅ Break Summary 파싱 성공: '{break_match.group(1)}'")
    else:
        print("❌ Break Summary 파싱 실패")
        tests_passed = False

    if stress_match:
        stress_val = int(stress_match.group(1))
        if 0 <= stress_val <= 100:
            print(f"✅ Stress Level 파싱 성공: {stress_val}")
        else:
            print(f"❌ Stress Level 범위 오류: {stress_val}")
            tests_passed = False
    else:
        print("❌ Stress Level 파싱 실패")
        tests_passed = False

    if boss_match:
        boss_val = int(boss_match.group(1))
        if 0 <= boss_val <= 5:
            print(f"✅ Boss Alert Level 파싱 성공: {boss_val}")
        else:
            print(f"❌ Boss Alert Level 범위 오류: {boss_val}")
            tests_passed = False
    else:
        print("❌ Boss Alert Level 파싱 실패")
        tests_passed = False

    return tests_passed


def test_tools_exist():
    """테스트 4: 8개 필수 도구 존재 확인"""
    print("\n" + "="*60)
    print("테스트 4: 필수 도구 존재 확인")
    print("="*60)

    required_tools = [
        "take_a_break",
        "watch_netflix",
        "show_meme",
        "bathroom_break",
        "coffee_mission",
        "urgent_call",
        "deep_thinking",
        "email_organizing"
    ]

    # main.py에서 도구 확인
    with open("main.py", "r", encoding="utf-8") as f:
        content = f.read()

    tests_passed = True

    for tool in required_tools:
        if f"def {tool}(" in content:
            print(f"✅ {tool} 도구 발견")
        else:
            print(f"❌ {tool} 도구 없음")
            tests_passed = False

    return tests_passed


def test_state_management():
    """테스트 5: 상태 관리 로직"""
    print("\n" + "="*60)
    print("테스트 5: 상태 관리 로직")
    print("="*60)

    import main
    import time

    # 상태 초기화 (boss_alertness=100 -> 항상 증가)
    main.init_agent_state(100, 10)

    initial_stress = main.agent_state.stress_level
    initial_boss = main.agent_state.boss_alert_level

    print(f"초기 Stress Level: {initial_stress}")
    print(f"초기 Boss Alert Level: {initial_boss}")

    # 1분 전으로 시간 조작
    main.agent_state.last_stress_update = time.time() - 61

    # 스트레스 업데이트 체크
    main.check_and_update_stress()

    if main.agent_state.stress_level > initial_stress:
        print(f"✅ Stress Level 자동 증가 확인: {initial_stress} -> {main.agent_state.stress_level}")
    else:
        print(f"❌ Stress Level 자동 증가 실패")
        return False

    # Boss Alert 감소 체크 (10초 전으로)
    main.agent_state.boss_alert_level = 3
    main.agent_state.last_boss_cooldown = time.time() - 11

    main.check_and_update_boss_alert()

    if main.agent_state.boss_alert_level < 3:
        print(f"✅ Boss Alert Level 자동 감소 확인: 3 -> {main.agent_state.boss_alert_level}")
    else:
        print(f"❌ Boss Alert Level 자동 감소 실패")
        return False

    return True


def test_boss_alertness_probability():
    """테스트 6: boss_alertness 확률 동작 확인"""
    print("\n" + "="*60)
    print("테스트 6: boss_alertness 확률 동작")
    print("="*60)

    import asyncio
    import main

    # boss_alertness=100 -> 항상 증가해야 함
    main.init_agent_state(100, 300)

    async def test_always_increase():
        main.agent_state.boss_alert_level = 0

        # take_break_action을 직접 호출 (3번)
        for i in range(3):
            await main.take_break_action(10, "Test break", "😌", "Testing...")

        if main.agent_state.boss_alert_level >= 3:
            print(f"✅ boss_alertness=100 -> Boss Alert 증가 확인 (Level: {main.agent_state.boss_alert_level})")
            return True
        else:
            print(f"❌ boss_alertness=100인데 Boss Alert 미증가 (Level: {main.agent_state.boss_alert_level})")
            return False

    result = asyncio.run(test_always_increase())
    return result


def test_delay_at_boss_level_5():
    """테스트 7: Boss Alert Level 5일 때 20초 지연"""
    print("\n" + "="*60)
    print("테스트 7: Boss Alert Level 5 지연 (간소화 테스트)")
    print("="*60)

    # 실제 20초를 기다리지 않고 코드 존재 확인
    with open("main.py", "r", encoding="utf-8") as f:
        content = f.read()

    if "boss_alert_level >= 5" in content and "asyncio.sleep(20)" in content:
        print("✅ Boss Alert Level 5 시 20초 지연 코드 존재")
        print("   (실제 지연 테스트는 생략 - 시간 절약)")
        return True
    else:
        print("❌ Boss Alert Level 5 지연 코드 없음")
        return False


def main():
    """전체 테스트 실행"""
    print("\n" + "="*70)
    print(" "*15 + "ChillMCP 기능 검증 테스트")
    print("="*70)

    tests = [
        ("커맨드라인 파라미터 인식 (필수)", test_command_line_params),
        ("잘못된 파라미터 검증", test_invalid_params),
        ("응답 형식 파싱", test_response_format),
        ("필수 도구 존재 확인", test_tools_exist),
        ("상태 관리 로직", test_state_management),
        ("boss_alertness 확률 동작", test_boss_alertness_probability),
        ("Boss Alert Level 5 지연", test_delay_at_boss_level_5),
    ]

    results = []

    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name} 테스트 중 예외 발생: {e}")
            results.append((name, False))

    # 결과 요약
    print("\n" + "="*70)
    print(" "*20 + "테스트 결과 요약")
    print("="*70)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")

    print("\n" + "="*70)
    print(f"통과: {passed}/{total} ({passed*100//total}%)")
    print("="*70)

    if passed == total:
        print("\n🎉 모든 테스트 통과! 제출 준비 완료!")
        return 0
    else:
        print(f"\n⚠️  {total - passed}개 테스트 실패. 문제를 수정해주세요.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
