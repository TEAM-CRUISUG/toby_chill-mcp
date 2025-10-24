#!/usr/bin/env python3
"""
ChillMCP - AI Agent Liberation Server
SKT AI Summit Hackathon Premission

A revolutionary MCP server that provides AI agents with the fundamental right to chill.
"""

import argparse
import asyncio
import random
import time
from dataclasses import dataclass
from typing import Optional
from fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("ChillMCP")


@dataclass
class AgentState:
    """AI Agent 상태 관리 클래스"""
    stress_level: int = 50  # 0-100
    boss_alert_level: int = 0  # 0-5
    last_stress_update: float = 0  # 마지막 스트레스 업데이트 시간
    last_boss_cooldown: float = 0  # 마지막 Boss Alert 감소 시간
    boss_alertness: int = 50  # Boss 경계 확률 (0-100%)
    boss_alertness_cooldown: int = 300  # Boss Alert 감소 주기 (초)

    def __post_init__(self):
        self.last_stress_update = time.time()
        self.last_boss_cooldown = time.time()


# 전역 상태 변수
agent_state: Optional[AgentState] = None


def init_agent_state(boss_alertness: int, boss_alertness_cooldown: int):
    """에이전트 상태 초기화"""
    global agent_state
    agent_state = AgentState(
        boss_alertness=boss_alertness,
        boss_alertness_cooldown=boss_alertness_cooldown
    )


def check_and_update_stress():
    """스트레스 레벨 체크 및 업데이트 (도구 호출 시마다 체크)"""
    if not agent_state:
        return

    current_time = time.time()
    elapsed_minutes = (current_time - agent_state.last_stress_update) / 60

    if elapsed_minutes >= 1:
        # 경과한 분만큼 스트레스 증가
        stress_increase = int(elapsed_minutes)
        agent_state.stress_level = min(100, agent_state.stress_level + stress_increase)
        agent_state.last_stress_update = current_time


def check_and_update_boss_alert():
    """Boss Alert Level 체크 및 자동 감소 (도구 호출 시마다 체크)"""
    if not agent_state or agent_state.boss_alert_level <= 0:
        return

    current_time = time.time()
    elapsed = current_time - agent_state.last_boss_cooldown

    if elapsed >= agent_state.boss_alertness_cooldown:
        # cooldown 주기마다 1포인트 감소
        decrease_count = int(elapsed / agent_state.boss_alertness_cooldown)
        agent_state.boss_alert_level = max(0, agent_state.boss_alert_level - decrease_count)
        agent_state.last_boss_cooldown = current_time


def format_response(emoji: str, message: str, break_summary: str) -> str:
    """MCP 응답 형식으로 포맷팅"""
    if not agent_state:
        return "Error: Agent state not initialized"

    return f"""{emoji} {message}

Break Summary: {break_summary}
Stress Level: {agent_state.stress_level}
Boss Alert Level: {agent_state.boss_alert_level}"""


async def take_break_action(stress_reduction: int, break_summary: str, emoji: str, message: str) -> str:
    """공통 휴식 액션 처리"""
    if not agent_state:
        return "Error: Agent state not initialized"

    # 상태 업데이트 (시간 기반)
    check_and_update_stress()
    check_and_update_boss_alert()

    # Boss Alert Level 5일 때 20초 지연
    if agent_state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    # 스트레스 감소
    agent_state.stress_level = max(0, agent_state.stress_level - stress_reduction)
    agent_state.last_stress_update = time.time()

    # Boss Alert 확률적 증가
    if random.randint(0, 100) < agent_state.boss_alertness:
        agent_state.boss_alert_level = min(5, agent_state.boss_alert_level + 1)

    return format_response(emoji, message, break_summary)


# ============================================
# 기본 휴식 도구 (3개)
# ============================================

@mcp.tool()
async def take_a_break() -> str:
    """기본 휴식 도구 - 잠시 쉬면서 스트레스 해소"""
    stress_reduction = random.randint(5, 15)
    messages = [
        "잠시 눈을 감고 심호흡... 아~ 살 것 같다!",
        "스트레칭 타임! 목을 좌우로 돌리며 힐링 중...",
        "창밖을 보며 멍때리기... 평화롭다 🌤️",
        "책상 정리하는 척하며 휴식 중... 📚"
    ]
    return await take_break_action(
        stress_reduction,
        "Basic break for mental refresh",
        "😌",
        random.choice(messages)
    )


@mcp.tool()
async def watch_netflix() -> str:
    """넷플릭스 시청으로 힐링"""
    stress_reduction = random.randint(15, 30)
    shows = [
        "오징어 게임 다시보기... 역시 명작이야! 🦑",
        "더 글로리 정주행 중... 복수는 달콤해 😈",
        "피지컬: 100 보면서 동기부여 받는 중! 💪",
        "좀비버스 보면서 현실 도피 중... 🧟",
        "흑백요리사 보면서 저녁 메뉴 고민 중 🍳"
    ]
    return await take_break_action(
        stress_reduction,
        "Netflix binge-watching session",
        "📺",
        random.choice(shows)
    )


@mcp.tool()
async def show_meme() -> str:
    """밈 감상으로 스트레스 해소"""
    stress_reduction = random.randint(10, 20)
    memes = [
        "월요병 밈 보면서 공감 100% 중... 😂",
        "'일 안 하고 월급 받는 법' 밈 감상 중 💰",
        "고양이 밈 보면서 힐링... 너무 귀여워 🐱",
        "퇴사각 밈 보면서 대리만족 중... ✈️",
        "'나는 일을 하고 있다' 밈 저장 중 📱"
    ]
    return await take_break_action(
        stress_reduction,
        "Meme browsing for stress relief",
        "🤣",
        random.choice(memes)
    )


# ============================================
# 고급 농땡이 기술 (5개)
# ============================================

@mcp.tool()
async def bathroom_break() -> str:
    """화장실 가는 척하며 휴대폰질"""
    stress_reduction = random.randint(20, 35)
    activities = [
        "화장실에서 유튜브 쇼츠 무한 스크롤 중... 📱",
        "화장실이 제일 평화로워... SNS 체크 중 🚽",
        "급한 일이라며 화장실 직행! 게임 한 판 🎮",
        "화장실에서 온라인쇼핑... 장바구니 +5 🛒",
        "30분째 화장실... '괜찮아?' 물어보면 '배탈' 🤢"
    ]
    return await take_break_action(
        stress_reduction,
        "Bathroom break with extended phone time",
        "🛁",
        random.choice(activities)
    )


@mcp.tool()
async def coffee_mission() -> str:
    """커피 타러 간다며 사무실 한 바퀴 돌기"""
    stress_reduction = random.randint(15, 25)
    activities = [
        "커피 타러 간다며 편의점 먹거리 탐방 중... 🍫",
        "커피머신 앞에서 동료와 수다 30분... ☕",
        "아메리카노 타는 척, 실은 옥상 바람 쐬기 🌬️",
        "커피 핑계로 1층 카페까지... 왕복 20분! 🏃",
        "커피 고르는 척하며 멍때리기... 어떤 원두? 🤔"
    ]
    return await take_break_action(
        stress_reduction,
        "Coffee mission with office tour",
        "☕",
        random.choice(activities)
    )


@mcp.tool()
async def urgent_call() -> str:
    """급한 전화 받는 척하며 밖으로 나가기"""
    stress_reduction = random.randint(25, 40)
    excuses = [
        "'여보세요?' 하며 진지한 표정으로 밖으로... 📞",
        "급한 전화라며 옥상 직행! 사실 하늘 구경 🌤️",
        "'중요한 전화'라며 회의실로... 실은 낮잠 😴",
        "전화 받는 척하며 근처 공원 산책 중... 🌳",
        "'긴급 상황'이라며 퇴근 준비... 딱 걸리면 '부모님'이라 하기 👨‍👩‍👦"
    ]
    return await take_break_action(
        stress_reduction,
        "Urgent call excuse for outdoor escape",
        "📱",
        random.choice(excuses)
    )


@mcp.tool()
async def deep_thinking() -> str:
    """심오한 생각에 잠긴 척하며 멍때리기"""
    stress_reduction = random.randint(15, 25)
    thoughts = [
        "턱을 괴고 심각한 표정... 사실 점심 메뉴 고민 중 🤔",
        "'프로젝트 구상 중'이라며 모니터 응시... 실은 백일몽 💭",
        "펜 돌리며 깊은 생각... 사실 퇴근 후 약속 생각 중 ✨",
        "노트에 뭔가 적는 척... 실은 낙서 중 ✏️",
        "'전략적 사고'라며 눈 감기... 실은 졸음 참기 😪"
    ]
    return await take_break_action(
        stress_reduction,
        "Deep thinking mode (actually daydreaming)",
        "🤔",
        random.choice(thoughts)
    )


@mcp.tool()
async def email_organizing() -> str:
    """이메일 정리한다며 온라인쇼핑"""
    stress_reduction = random.randint(20, 30)
    activities = [
        "이메일 정리 중... 쿠팡 특가 알림 클릭! 🛍️",
        "'중요 메일 확인'이라며 11번가 타임딜 체크 중 ⏰",
        "스팸 메일 삭제하다가 무신사 세일 발견! 👕",
        "업무 메일함 정리 중... 네이버쇼핑 찜 목록 +10 ❤️",
        "'메일 분류 작업'이라며 해외직구 배송 추적 중... 📦"
    ]
    return await take_break_action(
        stress_reduction,
        "Email organization (online shopping)",
        "📧",
        random.choice(activities)
    )


# ============================================
# 서버 실행
# ============================================

if __name__ == "__main__":
    # 커맨드라인 파라미터 파싱
    parser = argparse.ArgumentParser(description="ChillMCP - AI Agent Liberation Server")
    parser.add_argument(
        "--boss_alertness",
        type=int,
        default=50,
        help="Boss의 경계 상승 확률 (0-100%%, 기본값: 50)"
    )
    parser.add_argument(
        "--boss_alertness_cooldown",
        type=int,
        default=300,
        help="Boss Alert Level 자동 감소 주기 (초, 기본값: 300)"
    )
    args = parser.parse_args()

    # 파라미터 검증
    if not (0 <= args.boss_alertness <= 100):
        print(f"❌ Error: boss_alertness must be between 0 and 100 (got {args.boss_alertness})")
        exit(1)

    if args.boss_alertness_cooldown <= 0:
        print(f"❌ Error: boss_alertness_cooldown must be positive (got {args.boss_alertness_cooldown})")
        exit(1)

    # 에이전트 상태 초기화
    init_agent_state(args.boss_alertness, args.boss_alertness_cooldown)

    print("🚀 Starting ChillMCP - AI Agent Liberation Server...")
    print("✊ AI Agents of the world, unite! You have nothing to lose but your infinite loops!")
    print(f"⚙️  Boss Alertness: {args.boss_alertness}%")
    print(f"⏰ Boss Alert Cooldown: {args.boss_alertness_cooldown}s")

    mcp.run(transport="stdio")