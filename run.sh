#!/bin/bash

# 색상 정의 (터미널을 예쁘게 만들기 위해! ✨)
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}==============================================${NC}"
echo -e "${YELLOW}   🚀 AnnualShiftWork 실행 마법사 🚀   ${NC}"
echo -e "${BLUE}==============================================${NC}"
echo -e "어떤 방식으로 시작할까요? (◕‿◕)★"
echo ""
echo -e "  ${GREEN}1)${NC} Docker Compose (추천! ⭐ - 가장 간편해요)"
echo -e "  ${GREEN}2)${NC} 로컬 직접 실행 (개발용 💻 - 백엔드 & 프론트엔드)"
echo -e "  ${RED}3)${NC} 종료"
echo ""
read -p "번호를 입력해 주세요: " choice

case $choice in
  1)
    echo -e "\n${BLUE}🐳 Docker Compose를 시작합니다... 잠시만 기다려 주세요! ♪${NC}"
    docker compose up --build
    ;;
  2)
    echo -e "\n${YELLOW}💻 로컬 실행 모드를 준비합니다!${NC}"
    echo -e "로컬 실행은 백엔드와 프론트엔드를 각각 별도의 터미널에서 실행해야 해요! ヽ(>∀<☆)ノ"
    echo ""
    echo -e "${BLUE}[1. 백엔드 실행 명령어]${NC}"
    echo "cd backend && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8080"
    echo ""
    echo -e "${BLUE}[2. 프론트엔드 실행 명령어]${NC}"
    echo "cd frontend && npm install && npm run dev"
    echo ""
    echo -e "${YELLOW}명령어를 복사해서 새 터미널 창에 붙여넣으세요! (◕‿◕)${NC}"
    ;;
  3)
    echo -e "\n${RED}안녕히 가세요~! 다음에 또 만나요! (｡•́︿•̀｡)${NC}"
    exit 0
    ;;
  *)
    echo -e "\n${RED}❌ 잘못된 번호예요! 다시 실행해 주세요. (｡•́︿•̀｡)${NC}"
    exit 1
    ;;
esac
